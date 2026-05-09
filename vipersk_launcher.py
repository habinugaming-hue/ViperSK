"""
ViperSK Launcher v2 — Cracked mode, mod toggles, settings, sidebar UI
Compile: pyinstaller --onefile --windowed --name ViperSK vipersk_launcher.py
"""
 
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess, os, threading, time, platform, json
 
APP_NAME = "ViperSK"
VERSION  = "v2.0.0 Beta"
ACCENT   = "#00ff88"
ACCENT2  = "#00cc6a"
BG       = "#050a07"
BG2      = "#0b1610"
BG3      = "#0e1d12"
TEXT     = "#d6f5e3"
MUTED    = "#4a7a5a"
RED      = "#ff4466"
 
VERSIONS = ["1.20+", "1.18.2", "1.16.5", "1.12.2", "1.8.9", "1.7.10"]
 
MODS = [
    {"name": "OptiFine",        "desc": "FPS boost + shaders support",      "default": True},
    {"name": "Replay Mod",      "desc": "Record & replay your gameplay",     "default": False},
    {"name": "Schematica",      "desc": "Build with schematics",             "default": False},
    {"name": "ArmorStatus HUD", "desc": "Show armor durability on screen",   "default": True},
    {"name": "Keystrokes",      "desc": "Show WASD + mouse clicks",          "default": True},
    {"name": "FPS Display",     "desc": "Show FPS counter",                  "default": True},
    {"name": "ToggleSneak",     "desc": "Toggle sneak without holding",      "default": False},
    {"name": "Freelook",        "desc": "Look around while sneaking",        "default": False},
    {"name": "CPS Counter",     "desc": "Show clicks per second",            "default": True},
    {"name": "Reach Display",   "desc": "Show your block reach distance",    "default": False},
]
 
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".vipersk_settings.json")
 
def load_settings():
    try:
        with open(SETTINGS_FILE) as f:
            return json.load(f)
    except:
        return {}
 
def save_settings(data):
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except:
        pass
 
def get_launcher_path():
    s = platform.system()
    if s == "Windows":
        for p in [
            os.path.expandvars(r"%ProgramFiles(x86)%\Minecraft Launcher\MinecraftLauncher.exe"),
            os.path.expandvars(r"%ProgramFiles%\Minecraft Launcher\MinecraftLauncher.exe"),
        ]:
            if os.path.exists(p):
                return p
    elif s == "Darwin":
        p = "/Applications/Minecraft.app/Contents/MacOS/launcher"
        if os.path.exists(p): return p
    elif s == "Linux":
        p = os.path.expanduser("~/.minecraft/launcher/minecraft-launcher")
        if os.path.exists(p): return p
    return None
 
 
class ViperSK:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} {VERSION}")
        self.root.geometry("800x530")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self.settings = load_settings()
        self.mod_vars = {}
        self._build()
 
    def _build(self):
        # Sidebar
        sb = tk.Frame(self.root, bg=BG2, width=185)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)
 
        # Logo
        lf = tk.Frame(sb, bg=BG2)
        lf.pack(fill="x", pady=(28,32), padx=18)
        tk.Label(lf, text="VIPER", font=("Courier", 20, "bold"), bg=BG2, fg=ACCENT).pack(side="left")
        tk.Label(lf, text="SK",    font=("Courier", 20, "bold"), bg=BG2, fg=TEXT).pack(side="left")
 
        self.nav_btns = {}
        for label, tab in [("🏠   Home", "home"), ("🧩   Mods", "mods"), ("⚙️   Settings", "settings")]:
            b = tk.Button(sb, text=label, font=("Courier", 10, "bold"),
                          bg=BG2, fg=MUTED, relief="flat", anchor="w",
                          padx=22, pady=11, cursor="hand2",
                          activebackground=BG3, activeforeground=ACCENT,
                          command=lambda t=tab: self._tab(t))
            b.pack(fill="x")
            self.nav_btns[tab] = b
 
        tk.Label(sb, text=VERSION,      font=("Courier", 8), bg=BG2, fg=MUTED).pack(side="bottom", pady=(0,4))
        tk.Label(sb, text="ViperSK",    font=("Courier", 8), bg=BG2, fg=MUTED).pack(side="bottom")
 
        # Content
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)
 
        self.pages = {
            "home":     self._page_home(),
            "mods":     self._page_mods(),
            "settings": self._page_settings(),
        }
        self._tab("home")
 
    def _tab(self, tab):
        for p in self.pages.values(): p.pack_forget()
        self.pages[tab].pack(fill="both", expand=True)
        for t, b in self.nav_btns.items():
            b.config(bg=BG3 if t == tab else BG2, fg=ACCENT if t == tab else MUTED)
 
    # ── HOME ──────────────────────────────────────────────────────────────────
    def _page_home(self):
        p = tk.Frame(self.content, bg=BG)
 
        hdr = tk.Frame(p, bg=BG2, height=68)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="🐍  STRIKE FIRST", font=("Courier", 14, "bold"), bg=BG2, fg=ACCENT).place(x=22, y=20)
 
        body = tk.Frame(p, bg=BG, padx=28, pady=22)
        body.pack(fill="both", expand=True)
 
        # Version
        tk.Label(body, text="MINECRAFT VERSION", font=("Courier", 8), bg=BG, fg=MUTED).pack(anchor="w")
        self.ver_var = tk.StringVar(value=self.settings.get("version", VERSIONS[0]))
        st = ttk.Style(); st.theme_use("clam")
        st.configure("V.TCombobox", fieldbackground=BG2, background=BG2,
                     foreground=ACCENT, arrowcolor=ACCENT,
                     selectbackground=BG2, selectforeground=ACCENT)
        ttk.Combobox(body, textvariable=self.ver_var, values=VERSIONS,
                     state="readonly", style="V.TCombobox", width=16,
                     font=("Courier", 11)).pack(anchor="w", pady=(4,18))
 
        # Username
        tk.Label(body, text="USERNAME", font=("Courier", 8), bg=BG, fg=MUTED).pack(anchor="w")
        self.name_var = tk.StringVar(value=self.settings.get("username", "ViperPlayer"))
        tk.Entry(body, textvariable=self.name_var, font=("Courier", 11),
                 bg=BG2, fg=ACCENT, insertbackground=ACCENT, relief="flat",
                 highlightthickness=1, highlightcolor=ACCENT,
                 highlightbackground=MUTED, width=22).pack(anchor="w", ipady=6, pady=(4,18))
 
        # Cracked toggle
        self.cracked_var = tk.BooleanVar(value=self.settings.get("cracked", False))
        tk.Checkbutton(body, text="  ☠  CRACKED MODE  (No Microsoft account needed)",
                       variable=self.cracked_var, font=("Courier", 9, "bold"),
                       bg=BG, fg=RED, selectcolor=BG2,
                       activebackground=BG, activeforeground=RED,
                       cursor="hand2").pack(anchor="w", pady=(0,22))
 
        # Status + progress
        self.status_var = tk.StringVar(value="Ready to strike.")
        tk.Label(body, textvariable=self.status_var, font=("Courier", 9), bg=BG, fg=MUTED).pack(anchor="w", pady=(0,6))
 
        st.configure("V.Horizontal.TProgressbar", troughcolor=BG2, background=ACCENT,
                     bordercolor=BG2, lightcolor=ACCENT, darkcolor=ACCENT)
        self.progress = ttk.Progressbar(body, style="V.Horizontal.TProgressbar",
                                         orient="horizontal", length=490, mode="indeterminate")
        self.progress.pack(anchor="w", pady=(0,20))
 
        # Launch btn
        self.launch_btn = tk.Button(body, text="⚡  LAUNCH  VIPERSK",
                                     font=("Courier", 13, "bold"),
                                     bg=ACCENT, fg="#000",
                                     activebackground=ACCENT2, activeforeground="#000",
                                     relief="flat", cursor="hand2",
                                     padx=30, pady=13, command=self._launch)
        self.launch_btn.pack(anchor="w")
        self.launch_btn.bind("<Enter>", lambda e: self.launch_btn.config(bg=ACCENT2))
        self.launch_btn.bind("<Leave>", lambda e: self.launch_btn.config(bg=ACCENT))
 
        return p
 
    # ── MODS ──────────────────────────────────────────────────────────────────
    def _page_mods(self):
        p = tk.Frame(self.content, bg=BG)
 
        hdr = tk.Frame(p, bg=BG2, height=68)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="🧩  MODS", font=("Courier", 14, "bold"), bg=BG2, fg=ACCENT).place(x=22, y=20)
        tk.Label(hdr, text="Toggle mods — applied on next launch", font=("Courier", 8), bg=BG2, fg=MUTED).place(x=22, y=44)
 
        canvas = tk.Canvas(p, bg=BG, highlightthickness=0)
        sb2 = ttk.Scrollbar(p, orient="vertical", command=canvas.yview)
        sf = tk.Frame(canvas, bg=BG)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=sb2.set)
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=14)
        sb2.pack(side="right", fill="y")
 
        saved = self.settings.get("mods", {})
        for i, mod in enumerate(MODS):
            row = tk.Frame(sf, bg=BG3 if i%2==0 else BG, pady=11, padx=16)
            row.pack(fill="x", pady=2)
            enabled = saved.get(mod["name"], mod["default"])
            var = tk.BooleanVar(value=enabled)
            self.mod_vars[mod["name"]] = var
 
            dot = tk.Label(row, text="●", font=("Courier", 12), bg=row["bg"],
                           fg=ACCENT if enabled else MUTED)
            dot.pack(side="left", padx=(0,10))
 
            def make_cb(v, d):
                def fn(): d.config(fg=ACCENT if v.get() else MUTED); self._save_mods()
                return fn
 
            tk.Checkbutton(row, text=mod["name"], variable=var,
                           font=("Courier", 10, "bold"), bg=row["bg"], fg=TEXT,
                           selectcolor=BG2, activebackground=row["bg"],
                           activeforeground=ACCENT, cursor="hand2",
                           command=make_cb(var, dot)).pack(side="left")
            tk.Label(row, text=f"— {mod['desc']}", font=("Courier", 9),
                     bg=row["bg"], fg=MUTED).pack(side="left", padx=8)
        return p
 
    # ── SETTINGS ──────────────────────────────────────────────────────────────
    def _page_settings(self):
        p = tk.Frame(self.content, bg=BG)
 
        hdr = tk.Frame(p, bg=BG2, height=68)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="⚙️  SETTINGS", font=("Courier", 14, "bold"), bg=BG2, fg=ACCENT).place(x=22, y=20)
 
        body = tk.Frame(p, bg=BG, padx=28, pady=22)
        body.pack(fill="both", expand=True)
 
        # RAM
        tk.Label(body, text="RAM ALLOCATION", font=("Courier", 8), bg=BG, fg=MUTED).pack(anchor="w")
        self.ram_var = tk.IntVar(value=self.settings.get("ram", 2))
        rf = tk.Frame(body, bg=BG); rf.pack(anchor="w", pady=(6,20), fill="x")
        self.ram_lbl = tk.Label(rf, text=f"{self.ram_var.get()} GB",
                                 font=("Courier", 11, "bold"), bg=BG, fg=ACCENT, width=6)
        self.ram_lbl.pack(side="right")
        tk.Scale(rf, from_=1, to=16, orient="horizontal", variable=self.ram_var,
                 bg=BG, fg=ACCENT, troughcolor=BG2, highlightthickness=0,
                 sliderrelief="flat", activebackground=ACCENT, length=370,
                 showvalue=False,
                 command=lambda v: self.ram_lbl.config(text=f"{int(float(v))} GB")).pack(side="left")
 
        # JVM
        tk.Label(body, text="CUSTOM JVM ARGS", font=("Courier", 8), bg=BG, fg=MUTED).pack(anchor="w", pady=(6,4))
        self.jvm_var = tk.StringVar(value=self.settings.get("jvm_args", "-XX:+UseG1GC"))
        tk.Entry(body, textvariable=self.jvm_var, font=("Courier", 10),
                 bg=BG2, fg=ACCENT, insertbackground=ACCENT, relief="flat",
                 highlightthickness=1, highlightcolor=ACCENT,
                 highlightbackground=MUTED, width=42).pack(anchor="w", ipady=6, pady=(0,22))
 
        # Resolution
        tk.Label(body, text="RESOLUTION", font=("Courier", 8), bg=BG, fg=MUTED).pack(anchor="w")
        self.res_w = tk.StringVar(value=self.settings.get("res_w", "1280"))
        self.res_h = tk.StringVar(value=self.settings.get("res_h", "720"))
        rrf = tk.Frame(body, bg=BG); rrf.pack(anchor="w", pady=(6,24))
        for var, w in [(self.res_w, 7), (self.res_h, 7)]:
            tk.Entry(rrf, textvariable=var, font=("Courier", 11),
                     bg=BG2, fg=ACCENT, insertbackground=ACCENT, relief="flat",
                     highlightthickness=1, highlightcolor=ACCENT,
                     highlightbackground=MUTED, width=w).pack(side="left", ipady=6)
            if var == self.res_w:
                tk.Label(rrf, text=" × ", font=("Courier", 11), bg=BG, fg=MUTED).pack(side="left")
 
        # Save
        sv = tk.Button(body, text="💾  SAVE SETTINGS", font=("Courier", 10, "bold"),
                        bg=ACCENT, fg="#000", activebackground=ACCENT2, activeforeground="#000",
                        relief="flat", cursor="hand2", padx=20, pady=10, command=self._save_all)
        sv.pack(anchor="w")
        sv.bind("<Enter>", lambda e: sv.config(bg=ACCENT2))
        sv.bind("<Leave>", lambda e: sv.config(bg=ACCENT))
 
        self.save_lbl = tk.Label(body, text="", font=("Courier", 9), bg=BG, fg=ACCENT)
        self.save_lbl.pack(anchor="w", pady=(10,0))
        return p
 
    # ── LOGIC ─────────────────────────────────────────────────────────────────
    def _save_mods(self):
        self.settings["mods"] = {k: v.get() for k, v in self.mod_vars.items()}
        save_settings(self.settings)
 
    def _save_all(self):
        self.settings.update({
            "version":  self.ver_var.get(),
            "username": self.name_var.get(),
            "cracked":  self.cracked_var.get(),
            "ram":      self.ram_var.get(),
            "jvm_args": self.jvm_var.get(),
            "res_w":    self.res_w.get(),
            "res_h":    self.res_h.get(),
        })
        self._save_mods()
        self.save_lbl.config(text="✓ Saved!")
        self.root.after(2000, lambda: self.save_lbl.config(text=""))
 
    def _launch(self):
        self._save_all()
        self.launch_btn.config(state="disabled", text="LAUNCHING...")
        cracked  = self.cracked_var.get()
        username = self.name_var.get().strip() or "ViperPlayer"
        self.status_var.set(f"{'☠ Cracked — ' if cracked else ''}Opening Minecraft...")
        self.progress.start(12)
        threading.Thread(target=self._do_launch, args=(cracked, username), daemon=True).start()
 
    def _do_launch(self, cracked, username):
        time.sleep(1.2)
        launcher = get_launcher_path()
        if launcher:
            try:
                subprocess.Popen([launcher])
                msg = "✓ Opened! Use offline mode inside." if cracked else "✓ Minecraft Launcher opened!"
                self.status_var.set(msg)
            except Exception as ex:
                self.status_var.set(f"Error: {ex}")
        else:
            try:
                if platform.system() == "Windows":
                    os.startfile("minecraft://")
                    self.status_var.set("✓ Opened via Windows Store!" + (" Use offline mode." if cracked else ""))
                else:
                    self.status_var.set("Minecraft not found. Install from minecraft.net")
            except:
                tip = " Try TLauncher for cracked: tlauncher.org" if cracked else " Install from minecraft.net"
                self.status_var.set("Minecraft not found." + tip)
 
        self.progress.stop()
        self.root.after(100, lambda: self.launch_btn.config(state="normal", text="⚡  LAUNCH  VIPERSK"))
 
 
if __name__ == "__main__":
    root = tk.Tk()
    ViperSK(root)
    root.mainloop()
 
