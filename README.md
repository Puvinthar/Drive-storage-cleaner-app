# 🛡️ Aegis Agent - Intelligent Storage Guardian

> **"Not just a cleaner. A Safety Vault for your Digital Life."**

![Aegis Agent Badge](https://img.shields.io/badge/Status-Stable-success) ![Platform](https://img.shields.io/badge/Platform-Windows-blue) ![License](https://img.shields.io/badge/License-MIT-green)

---

## 🧐 The Problem
In the modern digital workspace, storage drives (C: / D:) become cluttered with "Digital Debris"—duplicate assets, abandoned `node_modules`, temporary cache, and forgotten large files. 

Existing cleaners are **too aggressive**, often deleting critical project files, professional assets (RAW/TIFF), or system components. Professionals need a tool that understands the difference between **"Junk"** and **"Work."**

## 💡 The Solution: Aegis Agent
**Aegis Agent** is a cross-platform (Windows-Optimized) Desktop Application architected for safety, speed, and intelligence. It doesn't just "delete files"; it analyzes them using a heuristic engine to protect your professional data while surgically removing the waste.

---

## ✨ Key Features

### 🧠 **Smart Heuristic Scanning**
- **Intelligent Classification**: Distinguishes between trash and valid project data.
- **Old Project Detection**: Finds `node_modules`, `venv`, and build folders (>30 days old) that are eating up GBs of space.
- **Unused File tracking**: Identifies large files (>1MB) that haven't been touched in over 60 days.

### 🛡️ **Safety Vault & "Work Mode"**
- **No-Touch Zones**: Hardcoded protection for `System32`, `Program Files`, and Windows folders.
- **Work Data Mode**: A dedicated toggle that strictly ignores professional file formats (`.tiff`, `.raw`, `.psd`, `.ai`) to prevent accidental data loss.
- **Recycle Bin Integration**: The "Clean" button moves files to the Recycle Bin first. **Nothing is lost forever** unless you choose to.

### ⚡ **Performance & UX**
- **Multithreaded Engine**: Scans gigabytes of data in seconds without freezing the UI.
- **Live Scan Feed**: Terminal-style real-time log of what the agent is doing.
- **Dashboard Health**: Visual indicators for your storage health.

### 🗑️ **Secure Shredder**
- For sensitive data you *actually* want gone forever, the **Secure Shred** features overwrites data 3 times with random noise before deletion, making recovery impossible.

---

## 🚀 How to Use

### Option 1: Run from Source
1. **Clone the Repo**
   ```bash
   git clone https://github.com/YourUsername/Aegis-Agent.git
   cd Aegis-Agent
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch**
   ```bash
   python main_ui.py
   ```

### Option 2: Standalone Executable
Navigate to the [Releases](https://github.com/YourUsername/Aegis-Agent/releases) section and download `AegisAgent.zip`. Extract and run `AegisAgent.exe`. No Python installation required!

---

## 📸 Screenshots
*(Add your screenshots here)*

---

## ⚖️ Copyright & License

**© 2026 Aegis Agent. All Rights Reserved.**

This project is licensed under the **MIT License** - see the `LICENSE` file for details.

*Disclaimer: While Aegis Agent is built with safety as a priority, the developers are not responsible for any data loss. Always verify the "Pending Actions" list before confirming deletion.*
