"""
ViperSK Launcher — Bridge to Official Minecraft Launcher
Compile to .exe with:  pyinstaller --onefile --windowed --name ViperSK vipersk_launcher.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys
import threading
import time
import platform

# ─── CONFIG ────────────────────────────────────────────────────────────────────
APP_NAME    = "ViperSK"
VERSION     = "v1.0.0 Beta"
ACCENT      = "#00ff88"
BG          = "#050a07"
BG2         = "#0b1610"
TEXT        = "#d6f5e3"
MUTED       = "#4a7a5a"

VERSIONS = ["1.20+", "1.18.2", "1.16.5", "1.12.2", "1.8.9", "1.7.10"]

# Official Minecraft launcher paths per OS
def get_launcher_path():
    system = platform.system()
    if system == "Windows":
        paths = [
            os.path.expandvars(r"%ProgramFiles(x86)%\Minecraft Launcher\MinecraftLauncher.exe"),
            os.path.expandvars(r"%ProgramFiles%\Minecraft Launcher\MinecraftLauncher.exe"),
            os.path.expandvars(r"%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-delta\windows-x64\java-runtime-delta\bin\javaw.exe"),
        ]
        for p in paths:
            if os.path.exists(p):
                return p
        return None
    elif system == "Darwin":  # macOS
        p = "/Applications/Minecraft.app/Contents/MacOS/launcher"
        return p if os.path.exists(p) else None
    elif system == "Linux":
        p = os.path.expanduser("~/.minecraft/launcher/minecraft-launcher")
        return p if os.path.exists(p) else None
    return None


# ─── UI ────────────────────────────────────────────────────────────────────────
class ViperSKLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} {VERSION}")
        self.root.geometry("680x440")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self.root.overrideredirect(False)

        self._drag_x = 0
        self._drag_y = 0
        self.progress_running = False

        self._build_ui()
        self._animate_logo()

    def _build_ui(self):
        # ── Header bar ──
        header = tk.Frame(self.root, bg=BG2, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        logo = tk.Label(header, text="VIPER", font=("Courier", 22, "bold"),
                        bg=BG2, fg=ACCENT)
        logo.place(x=28, y=10)
        self.logo_sk = tk.Label(header, text="SK", font=("Courier", 22, "bold"),
                                 bg=BG2, fg=TEXT)
        self.logo_sk.place(x=96, y=10)

        ver_lbl = tk.Label(header, text=VERSION, font=("Courier", 9),
                           bg=BG2, fg=MUTED)
        ver_lbl.place(x=30, y=36)

        # close button
        close_btn = tk.Label(header, text="✕", font=("Courier", 13),
                              bg=BG2, fg=MUTED, cursor="hand2")
        close_btn.place(x=644, y=16)
        close_btn.bind("<Button-1>", lambda e: self.root.quit())
        close_btn.bind("<Enter>", lambda e: close_btn.config(fg="#ff4466"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg=MUTED))

        # drag window
        header.bind("<ButtonPress-1>", self._start_drag)
        header.bind("<B1-Motion>", self._do_drag)

        # ── Body ──
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=24)

        # Version selector
        tk.Label(body, text="SELECT VERSION", font=("Courier", 9),
                 bg=BG, fg=MUTED).grid(row=0, column=0, sticky="w", pady=(0,6))

        self.ver_var = tk.StringVar(value=VERSIONS[0])
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Viper.TCombobox",
                        fieldbackground=BG2, background=BG2,
                        foreground=ACCENT, arrowcolor=ACCENT,
                        bordercolor=ACCENT, lightcolor=BG2,
                        darkcolor=BG2, selectbackground=BG2,
                        selectforeground=ACCENT, font=("Courier", 11))
        self.ver_combo = ttk.Combobox(body, textvariable=self.ver_var,
                                       values=VERSIONS, state="readonly",
                                       style="Viper.TCombobox", width=18,
                                       font=("Courier", 11))
        self.ver_combo.grid(row=1, column=0, sticky="w", pady=(0,20))

        # Username
        tk.Label(body, text="DISPLAY NAME (optional)", font=("Courier", 9),
                 bg=BG, fg=MUTED).grid(row=2, column=0, sticky="w", pady=(0,6))

        self.name_var = tk.StringVar(value="ViperPlayer")
        name_entry = tk.Entry(body, textvariable=self.name_var,
                              font=("Courier", 11), bg=BG2, fg=ACCENT,
                              insertbackground=ACCENT, relief="flat",
                              highlightthickness=1, highlightcolor=ACCENT,
                              highlightbackground=MUTED, width=22)
        name_entry.grid(row=3, column=0, sticky="w", ipady=6, pady=(0,28))

        # Status label
        self.status_var = tk.StringVar(value="Ready to strike.")
        self.status_lbl = tk.Label(body, textvariable=self.status_var,
                                    font=("Courier", 9), bg=BG, fg=MUTED)
        self.status_lbl.grid(row=4, column=0, sticky="w", pady=(0,8))

        # Progress bar
        style.configure("Viper.Horizontal.TProgressbar",
                        troughcolor=BG2, background=ACCENT,
                        bordercolor=BG2, lightcolor=ACCENT, darkcolor=ACCENT)
        self.progress = ttk.Progressbar(body, style="Viper.Horizontal.TProgressbar",
                                         orient="horizontal", length=400, mode="indeterminate")
        self.progress.grid(row=5, column=0, sticky="w", pady=(0,20))

        # Launch button
        self.launch_btn = tk.Button(
            body, text="⚡  LAUNCH  VIPERSK",
            font=("Courier", 13, "bold"),
            bg=ACCENT, fg="#000000",
            activebackground="#00cc6a", activeforeground="#000",
            relief="flat", cursor="hand2",
            padx=28, pady=12,
            command=self._launch
        )
        self.launch_btn.grid(row=6, column=0, sticky="w")
        self.launch_btn.bind("<Enter>", lambda e: self.launch_btn.config(bg="#00cc6a"))
        self.launch_btn.bind("<Leave>", lambda e: self.launch_btn.config(bg=ACCENT))

        # Snake deco
        tk.Label(body, text="🐍", font=("Courier", 64),
                 bg=BG, fg=BG2).place(x=430, y=60)
        tk.Label(body, text="STRIKE\nFIRST", font=("Courier", 28, "bold"),
                 bg=BG, fg=BG2, justify="right").place(x=400, y=200)

    def _animate_logo(self):
        colors = [TEXT, ACCENT]
        self._logo_state = 0
        def blink():
            self.logo_sk.config(fg=colors[self._logo_state % 2])
            self._logo_state += 1
            self.root.after(800, blink)
        blink()

    def _start_drag(self, e):
        self._drag_x = e.x
        self._drag_y = e.y

    def _do_drag(self, e):
        dx = e.x - self._drag_x
        dy = e.y - self._drag_y
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")

    def _launch(self):
        self.launch_btn.config(state="disabled", text="LAUNCHING...")
        self.status_var.set("Looking for Minecraft Launcher...")
        self.progress.start(12)
        threading.Thread(target=self._do_launch, daemon=True).start()

    def _do_launch(self):
        time.sleep(1.2)

        launcher = get_launcher_path()

        if launcher:
            self.status_var.set(f"Opening Minecraft Launcher...")
            time.sleep(0.8)
            try:
                subprocess.Popen([launcher])
                self.status_var.set("✓ Minecraft Launcher opened! Select your version inside.")
            except Exception as ex:
                self.status_var.set(f"Error: {ex}")
        else:
            # Launcher not found — try opening via Windows Store / ms-xboxlive
            self.status_var.set("Launcher not found — trying Windows Store...")
            time.sleep(0.6)
            try:
                if platform.system() == "Windows":
                    os.startfile("minecraft://")
                    self.status_var.set("✓ Minecraft opened via Windows Store!")
                else:
                    self.status_var.set("Minecraft Launcher not found. Please install it first.")
                    messagebox.showwarning(
                        "Launcher Not Found",
                        "The Minecraft Launcher was not found on your PC.\n\n"
                        "Please install it from:\nhttps://www.minecraft.net/download"
                    )
            except Exception as ex:
                self.status_var.set("Minecraft not found. Install from minecraft.net")
                messagebox.showwarning("Not Found",
                    "Install Minecraft from:\nhttps://www.minecraft.net/download")

        self.progress.stop()
        self.root.after(100, lambda: self.launch_btn.config(
            state="normal", text="⚡  LAUNCH  VIPERSK"))


# ─── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = ViperSKLauncher(root)
    root.mainloop()
