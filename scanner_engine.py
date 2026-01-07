import os
import hashlib
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import threading
from collections import defaultdict
from security_manager import SecurityManager

# Constants
CHUNK_SIZE = 8192
LARGE_FILE_THRESHOLD = 500 * 1024 * 1024 # 500MB
JUNK_EXTENSIONS = {'.tmp', '.log', '.bak', '.chk', '.dmp'}
PROJECT_FOLDERS = {'node_modules', 'venv', '__pycache__', 'target', 'build', 'dist', 'obj', 'bin'}

class ScannerEngine:
    def __init__(self):
        self.security_manager = SecurityManager()
        self.results = {
            'duplicates': [],
            'large_files': [],
            'junk_files': [],
            'old_projects': [],
            'stats': {'scanned_files': 0, 'scanned_dirs': 0}
        }
        self.is_scanning = False
        self._stop_event = threading.Event()

    def calculate_hash(self, file_path):
        """
        Calculate SHA-256 hash of a file.
        Method matches signature for ProcessPoolExecutor.
        """
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                # Read first chunk to fail fast on different files
                byte_block = f.read(CHUNK_SIZE)
                while byte_block:
                    sha256_hash.update(byte_block)
                    byte_block = f.read(CHUNK_SIZE)
            return (str(file_path), sha256_hash.hexdigest())
        except (PermissionError, OSError):
            return (str(file_path), None)

    def scan_directory(self, path: str, update_callback=None):
        """
        Main scanning method.
        """
        self.is_scanning = True
        self.results = {
            'duplicates': [],
            'large_files': [],
            'junk_files': [],
            'old_projects': [],
            'unused_files': [],  # New Category
            'stats': {'scanned_files': 0, 'scanned_dirs': 0}
        }
        self._stop_event.clear()

        path_obj = Path(path)
        if not path_obj.exists():
            print(f"Path does not exist: {path}")
            return self.results

        # Preliminary duplicate detection structure: size -> [paths]
        size_map = defaultdict(list)
        
        # We'll traverse first, collecting files and filtering 'No-Touch' zones
        files_to_hash = []
        
        print(f"Starting scan on {path}")
        
        # Define 60 days in seconds
        SIXTY_DAYS_SEC = 60 * 24 * 3600
        now = time.time()
        
        try:
            for root, dirs, files in os.walk(path):
                if self._stop_event.is_set():
                    break

                root_path = Path(root)
                
                # Check Old Project Folders
                if root_path.name in PROJECT_FOLDERS:
                    # Check age (modification time) - e.g., older than 30 days
                    try:
                        mtime = root_path.stat().st_mtime
                        if (time.time() - mtime) > (30 * 24 * 3600):
                            self.results['old_projects'].append({
                                'path': str(root_path),
                                'size': 0, # Calculation could be expensive, skip for now
                                'mtime': mtime
                            })
                    except OSError:
                        pass
                
                # Filter directories (stay out of protected ones if not scanned specifically)
                # But security_manager.is_safe_to_touch is mostly for file deletion.
                # We can prune walk if needed, but let's just check files for now.

                self.results['stats']['scanned_dirs'] += 1

                for file in files:
                    if self._stop_event.is_set():
                        break
                        
                    file_path = root_path / file
                    self.results['stats']['scanned_files'] += 1
                    
                    if update_callback and self.results['stats']['scanned_files'] % 100 == 0:
                        try:
                            f_size = file_path.stat().st_size / (1024 * 1024) # MB
                            update_callback(f"Scanning: {file} ({f_size:.2f} MB)")
                        except Exception:
                            update_callback(f"Scanning: {file}")

                    # 1. Safety Check (Skip if unsafe)
                    if not self.security_manager.is_safe_to_touch(file_path):
                        continue

                    try:
                        stat = file_path.stat()
                        size = stat.st_size

                        # 2. Large Files
                        if size > LARGE_FILE_THRESHOLD:
                            self.results['large_files'].append({
                                'path': str(file_path),
                                'size': size
                            })

                        # 3. Junk Files
                        if file_path.suffix.lower() in JUNK_EXTENSIONS:
                            self.results['junk_files'].append({
                                'path': str(file_path),
                                'size': size
                            })

                        # 4. Unused Files (> 60 Days)
                        # We use max(atime, mtime) to be safe against disabled atime
                        last_used = max(stat.st_atime, stat.st_mtime)
                        if (now - last_used) > SIXTY_DAYS_SEC:
                             # Additional check: Skip tiny files to avoid clutter
                             if size > 1024 * 1024:  # Only show unused files > 1MB
                                self.results['unused_files'].append({
                                    'path': str(file_path),
                                    'size': size,
                                    'days_unused': int((now - last_used) / 86400)
                                })

                        # 5. Duplicates Pre-Check (Group by size)
                        if size > 0: # Ignore empty files for duplicates
                            size_map[size].append(file_path)

                    except (PermissionError, OSError):
                        continue
        
        except Exception as e:
            print(f"Error during traversal: {e}")

        # Process Duplicates
        path_groups_to_check = [paths for size, paths in size_map.items() if len(paths) > 1]
        
        # Flatten list for hashing
        for group in path_groups_to_check:
            files_to_hash.extend(group)

        # Hash files in parallel
        if files_to_hash:
            if update_callback:
                update_callback("Analyzing duplicates...")
                
            hash_map = defaultdict(list)
            
            # Use separate function for multiprocessing compatibility
            # In a real script execution, this needs to be imported or static
            # Since this is a class method, ProcessPool might have pickling issues if not careful.
            # We'll use a wrapper or static method ideally, but let's try instance method first if defined at module level.
            # Actually, calculate_hash is an instance method. It's better to be static.
            
            with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
                # We pass str(p) generally to avoid pickling Path objects issues in some cases,
                # but Path is picklable. Let's send paths.
                # Note: 'calculate_hash' needs to be top-level or static for picking in some python versions/envs.
                # Let's make it independent.
                
                futures = {executor.submit(calculate_hash_static, p): p for p in files_to_hash}
                
                completed_count = 0
                total_hashes = len(futures)
                
                for future in as_completed(futures):
                    if self._stop_event.is_set():
                        break
                    
                    path_str, f_hash = future.result()
                    if f_hash:
                        hash_map[f_hash].append(path_str)
                    
                    completed_count += 1
                    if update_callback and completed_count % 10 == 0:
                        update_callback(f"Hashing {completed_count}/{total_hashes} candidates")

            # Finalize duplicates
            for f_hash, paths in hash_map.items():
                if len(paths) > 1:
                    self.results['duplicates'].append({
                        'hash': f_hash,
                        'paths': paths,
                        'size': os.path.getsize(paths[0])
                    })

        self.is_scanning = False
        if update_callback:
            update_callback("Scan Complete")
            
        return self.results

    def stop_scan(self):
        self._stop_event.set()

def calculate_hash_static(file_path):
    """
    Static wrapper for hashing to ensure picklability.
    """
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            byte_block = f.read(CHUNK_SIZE)
            while byte_block:
                sha256_hash.update(byte_block)
                byte_block = f.read(CHUNK_SIZE)
        return (str(file_path), sha256_hash.hexdigest())
    except (PermissionError, OSError):
        return (str(file_path), None)
