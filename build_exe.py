import PyInstaller.__main__
import os
import shutil

# Clean previous build to ensure fresh package
if os.path.exists('dist'):
    try:
        shutil.rmtree('dist')
    except Exception as e:
        print(f"Warning cleaning dist: {e}")

if os.path.exists('build'):
    try:
        shutil.rmtree('build')
    except Exception as e:
        print(f"Warning cleaning build: {e}")

print("Starting Build Process...")

PyInstaller.__main__.run([
    'main_ui.py',
    '--name=AegisAgent',
    '--noconsole',                  # Hide the terminal window
    '--onedir',                     # Create a folder distribution (easier to debug and faster start)
    '--collect-all=customtkinter',  # Collect CustomTkinter themes/json
    '--collect-all=pystray',        # Collect pystray dependencies
    '--collect-all=PIL',            # Collect Pillow dependencies
    '--hidden-import=pystray._win32', # Ensure win32 backend is included
    '--clean',                      # Clean cache
    '--noconfirm',                  # Overwrite output
])

print("-" * 50)
print("BUILD SUCCESSFUL!")
print("Your application is ready at: dist/AegisAgent/AegisAgent.exe")
print("You can zip the 'AegisAgent' folder inside 'dist' to share it with users.")
print("-" * 50)
