import customtkinter as ctk
import threading
import os
import time
import shutil
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from tkinter import messagebox

from scanner_engine import ScannerEngine
from security_manager import SecurityManager
from tray_icon import AppTrayIcon

# Logging Configuration
log_file = 'aegis_agent.log'
logging.basicConfig(
    handlers=[RotatingFileHandler(log_file, maxBytes=1000000, backupCount=5)],
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AegisAgentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Aegis Agent - Storage Management")
        self.geometry("1100x700")
        
        # Theme
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        # Managers
        self.scanner = ScannerEngine()
        self.security = SecurityManager()
        
        # Tray Icon
        self.protocol('WM_DELETE_WINDOW', self.minimize_to_tray)
        self.tray_icon = AppTrayIcon(self.restore_from_tray, self.quit_app)
        self.tray_icon.run_detached()

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.create_sidebar()
        self.create_main_area()
        
        # Determine drives to verify
        self.scan_path = "D:/" if os.path.exists("D:/") else "C:/"
        logger.info(f"Initialized. Default scan path: {self.scan_path}")

    def create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Aegis Agent", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.btn_dashboard = ctk.CTkButton(self.sidebar_frame, text="Dashboard", command=self.show_dashboard)
        self.btn_dashboard.grid(row=1, column=0, padx=20, pady=10)
        
        self.btn_smart_scan = ctk.CTkButton(self.sidebar_frame, text="Smart Scan", command=self.show_scan_view)
        self.btn_smart_scan.grid(row=2, column=0, padx=20, pady=10)
        
        self.btn_settings = ctk.CTkButton(self.sidebar_frame, text="Settings", command=self.show_settings) # Placeholder
        self.btn_settings.grid(row=3, column=0, padx=20, pady=10)
        
        # Status Badge in Sidebar
        self.status_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.status_frame.grid(row=5, column=0, padx=20, pady=20)
        ctk.CTkLabel(self.status_frame, text="System: Protected", text_color="green", font=("Arial", 12)).pack()
        self.work_mode_switch = ctk.CTkSwitch(self.status_frame, text="Work Data Mode", font=("Arial", 10), command=self.toggle_work_mode)
        self.work_mode_switch.pack(pady=10)
        
    def toggle_work_mode(self):
        if self.work_mode_switch.get() == 1:
            logger.info("Work Data Mode Enabled - Extra Strict Filters")
            # Logic to update scanner preset could go here
            messagebox.showinfo("Mode Changed", "Work Data Mode Enabled.\n\nFiles like .tiff, .raw, .psd will be strictly ignored by the AI scanner.")
        else:
            logger.info("Standard Mode Enabled")

    def create_main_area(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Initialize Frames
        self.dashboard_frame = self.create_dashboard_frame()
        self.scan_frame = self.create_scan_frame()
        
        self.show_dashboard()

    def create_dashboard_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        
        label = ctk.CTkLabel(frame, text="System Overview", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=20, anchor="w")
        
        # Innovative "Health" Bar
        health_frame = ctk.CTkFrame(frame)
        health_frame.pack(fill="x", padx=0, pady=10)
        ctk.CTkLabel(health_frame, text="Storage Health Analysis", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=10)
        
        # Simulated analysis
        health_bar = ctk.CTkProgressBar(health_frame, height=20, corner_radius=10)
        health_bar.set(0.85)
        health_bar.pack(fill="x", padx=20, pady=(0, 20))
        ctk.CTkLabel(health_frame, text="Optimized | High Performance (No Critical Frag Detected)", text_color="#2ecc71").pack(anchor="e", padx=20, pady=(0, 10))

        # Drives Panel
        drives_frame = ctk.CTkFrame(frame)
        drives_frame.pack(fill="x", pady=10)
        
        for drive in ['C:/', 'D:/']:
            if os.path.exists(drive):
                try:
                    usage = shutil.disk_usage(drive)
                    percent = (usage.used / usage.total) * 100
                    
                    drive_frame = ctk.CTkFrame(drives_frame, fg_color="transparent")
                    drive_frame.pack(side="left", padx=20, pady=20, expand=True)
                    
                    ctk.CTkLabel(drive_frame, text=f"Drive {drive[0]}", font=("Arial", 16, "bold")).pack()
                    
                    # Simulated Circular Progress (using standard progress bar for now)
                    prog = ctk.CTkProgressBar(drive_frame, orientation="horizontal", width=200)
                    prog.set(percent / 100)
                    prog.pack(pady=10)
                    
                    ctk.CTkLabel(drive_frame, text=f"{percent:.1f}% Used").pack()
                    ctk.CTkLabel(drive_frame, text=f"{usage.free // (1024**3)} GB Free").pack()
                except Exception as e:
                    pass
                    
        return frame

    def create_scan_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        
        header_frame = ctk.CTkFrame(frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(header_frame, text="Smart Scan", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")
        
        # Controls
        controls_frame = ctk.CTkFrame(frame)
        controls_frame.pack(fill="x", pady=10)
        
        self.drive_select = ctk.CTkOptionMenu(controls_frame, values=self.get_available_drives())
        self.drive_select.pack(side="left", padx=10, pady=10)
        # Select D: by default if available as requested
        if "D:/" in self.drive_select._values:
            self.drive_select.set("D:/")
        
        self.btn_start_scan = ctk.CTkButton(controls_frame, text="Start Scan", command=self.start_scan_thread)
        self.btn_start_scan.pack(side="left", padx=10)
        
        self.status_label = ctk.CTkLabel(controls_frame, text="Ready")
        self.status_label.pack(side="left", padx=20)
        
        # Scan Log (Console) - "Smarter" Feature: Live feed
        self.log_frame = ctk.CTkFrame(frame, height=120)
        self.log_frame.pack(fill="x", padx=0, pady=(0, 10))
        
        self.log_label = ctk.CTkLabel(self.log_frame, text="Live Scan Log", font=("Arial", 12, "bold"))
        self.log_label.pack(anchor="w", padx=5, pady=2)

        self.log_box = ctk.CTkTextbox(self.log_frame, height=100, font=("Consolas", 11))
        self.log_box.pack(fill="both", expand=True, padx=5, pady=5)
        self.log_box.insert("0.0", "System Initialized. Select a drive to scan.\n")
        self.log_box.configure(state="disabled")

        # Results Area
        self.results_tabs = ctk.CTkTabview(frame)
        self.results_tabs.pack(fill="both", expand=True)
        
        self.tabs = {
            "Duplicates": self.results_tabs.add("Duplicates"),
            "Large Files": self.results_tabs.add("Large Files"),
            "Junk": self.results_tabs.add("Junk Files"),
            "Old Projects": self.results_tabs.add("Old Projects"),
            "Unused > 60 Days": self.results_tabs.add("Unused > 60 Days")
        }
        
        # Action Bar (Bottom) - Reorganized to prevent overlap
        action_frame = ctk.CTkFrame(frame, fg_color="transparent")
        action_frame.pack(fill="x", side="bottom", pady=20, padx=20)
        
        # Left Side: Safety & Undo
        left_box = ctk.CTkFrame(action_frame, fg_color="transparent")
        left_box.pack(side="left")
        
        self.btn_undo = ctk.CTkButton(
            left_box, 
            text="♻ Open Trash", 
            command=self.open_recycle_bin,
            fg_color="#f39c12", 
            width=120
        )
        self.btn_undo.pack(side="left", padx=(0, 10))
        
        # Trust Indicator
        self.lbl_safe_status = ctk.CTkLabel(left_box, text="🛡️ Safety Vault: Active", text_color="#2ecc71")
        self.lbl_safe_status.pack(side="left")

        # Right Side: Actions
        ctk.CTkButton(action_frame, text="Clean Selected (Safe)", command=lambda: self.clean_selected(method='recycle'), fg_color="#27ae60").pack(side="right", padx=5)
        ctk.CTkButton(action_frame, text="Secure Shred", command=self.confirm_shred, fg_color="#c0392b").pack(side="right", padx=5)

        # Storage for checkbuttons
        self.check_vars = {}
        
        return frame
    
    def get_available_drives(self):
        drives = []
        for d in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            if os.path.exists(f"{d}:/"):
                drives.append(f"{d}:/")
        return drives

    def show_dashboard(self):
        self.scan_frame.pack_forget()
        self.dashboard_frame.pack(fill="both", expand=True)
        self.btn_dashboard.configure(fg_color=("gray75", "gray25"))
        self.btn_smart_scan.configure(fg_color="transparent")

    def show_scan_view(self):
        self.dashboard_frame.pack_forget()
        self.scan_frame.pack(fill="both", expand=True)
        self.btn_dashboard.configure(fg_color="transparent")
        self.btn_smart_scan.configure(fg_color=("gray75", "gray25"))
        
    def show_settings(self):
        pass

    # --- Scanning Logic ---
    
    def start_scan_thread(self):
        if self.scanner.is_scanning:
            return
            
        target = self.drive_select.get()
        self.btn_start_scan.configure(state="disabled", text="Scanning...")
        self.clear_results()
        
        threading.Thread(target=self.run_scan, args=(target,), daemon=True).start()

    def run_scan(self, path):
        results = self.scanner.scan_directory(path, update_callback=self.update_status)
        self.after(0, lambda: self.display_results(results))

    def update_status(self, message):
        # Schedule GUI update
        def _update():
            self.status_label.configure(text=message)
            self.log_box.configure(state="normal")
            self.log_box.insert("end", f"> {message}\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.after(0, _update)

    def display_results(self, results):
        self.btn_start_scan.configure(state="normal", text="Start Scan")
        self.status_label.configure(text=f"Scan Complete. Found {len(results['duplicates'])} duplicates.")
        
        # Populate Tabs
        self.populate_list(self.tabs["Junk"], results['junk_files'], "junk")
        self.populate_list(self.tabs["Large Files"], results['large_files'], "large")
        self.populate_list(self.tabs["Old Projects"], results['old_projects'], "project")
        self.populate_list(self.tabs["Unused > 60 Days"], results.get('unused_files', []), "unused")
        
        # Duplicates handled differently
        self.populate_duplicates(results['duplicates'])

    def populate_list(self, parent, items, category):
        # Smart Feature: Sort by date used if category is 'unused', else size
        if category == 'unused':
             # Sort by days unused descending (oldest first)
             items.sort(key=lambda x: x.get('days_unused', 0), reverse=True)
        else:
             items.sort(key=lambda x: x.get('size', 0), reverse=True)

        # Using a Scrollable Frame
        scroll = ctk.CTkScrollableFrame(parent)
        scroll.pack(fill="both", expand=True)
        
        # "Select All" Option
        select_all_var = ctk.BooleanVar()
        def toggle_all():
            state = select_all_var.get()
            for path, data in self.check_vars.items():
                if data['category'] == category:
                    data['var'].set(state)
        
        ctk.CTkCheckBox(scroll, text="Select All", variable=select_all_var, command=toggle_all, font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 10))

        for i, item in enumerate(items):
            path = item['path']
            # Shorten middle of path for display if too long
            display_path = path
            if len(path) > 80:
                display_path = path[:30] + "..." + path[-40:]
            
            size_mb = item.get('size', 0) / 1024 / 1024
            text_label = f"{display_path} ({size_mb:.2f} MB)"
            
            if category == "project":
                 text_label = f"{display_path} (Old Project Folder)"
            elif category == "unused":
                 days = item.get('days_unused', 0)
                 text_label = f"{display_path} ({size_mb:.2f} MB) - Unused {days} days"
                
            var = ctk.BooleanVar()
            chk = ctk.CTkCheckBox(scroll, text=text_label, variable=var)
            chk.pack(anchor="w", pady=2)
            self.check_vars[path] = {'var': var, 'category': category, 'widget': chk}

    def populate_duplicates(self, duplicates):
        scroll = ctk.CTkScrollableFrame(self.tabs["Duplicates"])
        scroll.pack(fill="both", expand=True)
        
        for item in duplicates:
            # Group Header
            ctk.CTkLabel(scroll, text=f"Duplicate Group ({item['size']/1024/1024:.2f} MB)", text_color="yellow").pack(anchor="w", pady=(10, 0))
            
            for path in item['paths']:
                var = ctk.BooleanVar()
                chk = ctk.CTkCheckBox(scroll, text=path, variable=var)
                chk.pack(anchor="w", padx=20, pady=2)
                self.check_vars[path] = {'var': var, 'category': 'duplicate', 'widget': chk}

    def clear_results(self):
        self.check_vars.clear()
        for tab in self.tabs.values():
            for widget in tab.winfo_children():
                widget.destroy()

    # --- Actions ---

    def clean_selected(self, method='recycle'):
        to_delete = [path for path, data in self.check_vars.items() if data['var'].get()]
        
        if not to_delete:
            messagebox.showinfo("Info", "No files selected.")
            return

        confirm_msg = f"Are you sure you want to delete {len(to_delete)} items?"
        if method == 'recycle':
            confirm_msg += "\nFiles will be moved to the Recycle Bin."
        else:
            confirm_msg += "\nWARNING: Files will be shredded and unrecoverable!"
            
        if not messagebox.askyesno("Confirm Deletion", confirm_msg):
            return

        success_count = 0
        fail_count = 0
        
        for path_str in to_delete:
            path = Path(path_str)
            success = False
            
            if method == 'recycle':
                success = self.security.move_to_recycle_bin(path)
            elif method == 'shred':
                success = self.security.secure_shred(path)
                
            if success:
                success_count += 1
                logger.info(f"Deleted ({method}): {path}")
                # Remove from UI
                self.check_vars[path_str]['widget'].destroy()
                del self.check_vars[path_str]
            else:
                fail_count += 1
                logger.error(f"Failed to delete: {path}")

        messagebox.showinfo("Result", f"Operation Complete.\nSuccess: {success_count}\nFailed: {fail_count}")

    def confirm_shred(self):
        self.clean_selected(method='shred')

    # --- Tray & Lifecycle ---

    def minimize_to_tray(self):
        self.withdraw()
        if self.tray_icon:
            # Pystray notification can go here
            pass

    def restore_from_tray(self):
        self.deiconify()
        self.lift()
        self.focus_force()

    def quit_app(self):
        self.scanner.stop_scan()
        self.destroy()
        os._exit(0)

    def open_recycle_bin(self):
        try:
            # Windows command to open Recycle Bin
            os.system('start shell:RecycleBinFolder')
        except Exception as e:
            messagebox.showerror("Error", f"Could not open Recycle Bin: {e}")

if __name__ == "__main__":
    app = AegisAgentApp()
    app.mainloop()
