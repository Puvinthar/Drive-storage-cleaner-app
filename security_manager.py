import os
import random
import shutil
from pathlib import Path
from send2trash import send2trash

class SecurityManager:
    def __init__(self):
        self.PROTECTED_DIRS = [
            Path(os.environ.get('SystemRoot', 'C:\\Windows')),
            Path(os.environ.get('ProgramFiles', 'C:\\Program Files')),
            Path(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)')),
            Path(os.path.join(os.environ.get('USERPROFILE', ''), 'AppData', 'Local', 'Microsoft')),
        ]
        
        # Load additional protected paths from JSON if available
        self._load_protected_list()

        # Common project file extensions to be careful with (Space/Medical Data Preset logic could be expanded here)
        self.SENSITIVE_EXTENSIONS = {'.tiff', '.raw', '.dcm', '.psd', '.ai'}

    def _load_protected_list(self):
        import json
        json_path = Path("protected_files.json")
        if json_path.exists():
            try:
                with open(json_path, 'r') as f:
                    data = json.load(f)
                    for p in data.get('protected_dirs', []):
                        self.PROTECTED_DIRS.append(Path(p))
            except Exception as e:
                print(f"Error loading protected list: {e}")


    def is_safe_to_touch(self, path: Path) -> bool:
        """
        Check if a file is in a protected directory or has a sensitive extension.
        """
        try:
            resolved_path = path.resolve()
            
            # Check if path is within protected directories
            for protected in self.PROTECTED_DIRS:
                # Check if protected dir exists to avoid errors on resolved_path relative_to
                if protected.exists():
                    try:
                        resolved_path.relative_to(protected)
                        return False # It is inside a protected dir
                    except ValueError:
                        continue
            
            # Check sensitive extensions
            if resolved_path.suffix.lower() in self.SENSITIVE_EXTENSIONS:
                return False
                
            return True
        except Exception as e:
            # If we can't verify safety, assume it's unsafe
            return False

    def can_delete(self, path: Path) -> bool:
        """
        Double check before deletion mechanisms.
        """
        return self.is_safe_to_touch(path) and os.access(path, os.W_OK)

    def move_to_recycle_bin(self, path: Path):
        """
        Safe delete: Move to Recycle Bin.
        """
        if self.can_delete(path):
            try:
                send2trash(str(path))
                return True
            except Exception as e:
                print(f"Error sending to trash: {e}")
                return False
        return False

    def secure_shred(self, path: Path, passes=3):
        """
        Secure delete: Overwrite data before deletion.
        """
        if not self.can_delete(path):
            return False
            
        try:
            length = path.stat().st_size
            with open(path, "wb") as f:
                for _ in range(passes):
                    f.seek(0)
                    f.write(os.urandom(length))
            os.remove(path)
            return True
        except Exception as e:
            print(f"Shred error: {e}")
            return False

