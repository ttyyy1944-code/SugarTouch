#!/usr/bin/env python3
"""SugarTouch: lightweight floating keyboard for Minecraft Java on X11."""
import os
import re
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox

APP = "SugarTouch"
KEYS = {
    "W": "w", "A": "a", "S": "s", "D": "d",
    "SPACE": "space", "SHIFT": "Shift_L", "CTRL": "Control_L",
    "E": "e", "Q": "q", "F": "f", "ESC": "Escape",
}
TARGET_RE = os.environ.get(
    "SUGARTOUCH_WINDOW_RE",
    r"(?i)(minecraft|lwjgl|prism launcher|tlauncher)"
)

def run_xdotool(*args):
    try:
        return subprocess.run(
            ["xdotool", *args], stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, timeout=2, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return None

def find_game_window():
    explicit = os.environ.get("SUGARTOUCH_TARGET")
    if explicit:
        return explicit
    result = run_xdotool("search", "--onlyvisible", "--name", TARGET_RE)
    if result and result.returncode == 0:
        ids = result.stdout.strip().splitlines()
        if ids:
            return ids[-1]
    return None

class SugarTouch:
    def __init__(self, root):
        self.root = root
        self.target = None
        self.held = set()
        self.buttons = {}
        self.drag_origin = None
        root.title(APP)
        root.geometry("270x350+40+80")
        root.configure(bg="#101827")
        root.resizable(False, False)
        root.attributes("-topmost", True)
        root.overrideredirect(True)

        # Override-redirect keeps the small panel outside normal window focus
        # management. Some window managers/X servers may still change focus
        # when the panel is touched; game input is sent to its X11 window ID.
        root.update_idletasks()
        try:
            root.tk.call("wm", "attributes", root._w, "-type", "dock")
        except tk.TclError:
            pass

        header = tk.Frame(root, bg="#172943", height=34)
        header.pack(fill="x")
        title = tk.Label(header, text="  SUGAR TOUCH", bg="#172943",
                         fg="#7dd3fc", font=("DejaVu Sans", 10, "bold"))
        title.pack(side="left", pady=7)
        close = tk.Label(header, text="✕", bg="#172943", fg="#fca5a5",
                         font=("DejaVu Sans", 12, "bold"), padx=10)
        close.pack(side="right")
        close.bind("<Button-1>", lambda _e: self.shutdown())
        for widget in (header, title):
            widget.bind("<ButtonPress-1>", self.start_drag)
            widget.bind("<B1-Motion>", self.drag)

        self.status = tk.Label(root, text="Buscando Minecraft…",
                               bg="#101827", fg="#a7b4c8",
                               font=("DejaVu Sans", 8))
        self.status.pack(fill="x", pady=(5, 2))

        body = tk.Frame(root, bg="#101827")
        body.pack(padx=10, pady=5, fill="both", expand=True)

        dpad = tk.Frame(body, bg="#101827")
        dpad.pack()
        self.add_button(dpad, "W", 0, 1, "W", 48, 42)
        self.add_button(dpad, "A", 1, 0, "A", 48, 42)
        self.add_button(dpad, "S", 1, 1, "S", 48, 42)
        self.add_button(dpad, "D", 1, 2, "D", 48, 42)

        actions = tk.Frame(body, bg="#101827")
        actions.pack(pady=8)
        for label in ("SPACE", "SHIFT"):
            self.add_button(actions, label, 0, len(self.buttons) % 2,
                            label, 105, 38)
        actions2 = tk.Frame(body, bg="#101827")
        actions2.pack()
        for i, label in enumerate(("E", "Q", "F", "CTRL", "ESC")):
            self.add_button(actions2, label, 0, i, label, 43, 36)

        footer = tk.Frame(root, bg="#101827")
        footer.pack(fill="x", padx=10, pady=(2, 10))
        tk.Button(footer, text="⟳ Buscar juego", command=self.refresh_target,
                  bg="#24364f", fg="white", relief="flat",
                  activebackground="#365273").pack(side="left", fill="x", expand=True)
        tk.Button(footer, text="SOLTAR TODO", command=self.release_all,
                  bg="#7f2938", fg="white", relief="flat",
                  activebackground="#a33b4d").pack(side="left", padx=(6, 0), fill="x", expand=True)

        self.refresh_target()
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)
        self.root.bind("<Destroy>", self.on_destroy)

    def add_button(self, parent, label, row, col, key, width, height):
        button = tk.Label(
            parent, text=label, width=max(2, width // 9),
            height=max(1, height // 20), bg="#263b58", fg="#f1f5f9",
            font=("DejaVu Sans", 10, "bold"), relief="raised", bd=2
        )
        button.grid(row=row, column=col, padx=3, pady=3, sticky="nsew")
        button.bind("<ButtonPress-1>", lambda _e, k=key: self.press(k))
        button.bind("<ButtonRelease-1>", lambda _e, k=key: self.release(k))
        button.bind("<Leave>", lambda _e, k=key: self.release(k))
        self.buttons[key] = button

    def refresh_target(self):
        self.target = find_game_window()
        if self.target:
            self.status.config(text=f"Minecraft detectado · ventana {self.target}",
                               fg="#86efac")
        else:
            self.status.config(text="No detectado · abre Minecraft y vuelve a buscar",
                               fg="#fbbf24")

    def press(self, key):
        if key in self.held:
            return
        if not self.target:
            self.refresh_target()
        if not self.target:
            self.status.config(text="No encuentro la ventana del juego",
                               fg="#fca5a5")
            return
        xkey = KEYS[key]
        result = run_xdotool("keydown", "--window", self.target, xkey)
        if result and result.returncode == 0:
            self.held.add(key)
            self.buttons[key].config(bg="#087e8b", relief="sunken")

    def release(self, key):
        if key not in self.held:
            return
        if self.target:
            run_xdotool("keyup", "--window", self.target, KEYS[key])
        self.held.discard(key)
        self.buttons[key].config(bg="#263b58", relief="raised")

    def release_all(self):
        for key in list(self.held):
            if self.target:
                run_xdotool("keyup", "--window", self.target, KEYS[key])
            self.held.discard(key)
            self.buttons[key].config(bg="#263b58", relief="raised")

    def start_drag(self, event):
        self.drag_origin = (event.x_root - self.root.winfo_x(),
                            event.y_root - self.root.winfo_y())

    def drag(self, event):
        if self.drag_origin:
            x = event.x_root - self.drag_origin[0]
            y = event.y_root - self.drag_origin[1]
            self.root.geometry(f"+{x}+{y}")

    def on_destroy(self, event):
        if event.widget is self.root:
            self.release_all()

    def shutdown(self):
        self.release_all()
        self.root.destroy()

if __name__ == "__main__":
    if not shutil.which("xdotool"):
        print("SugarTouch necesita xdotool. Instálalo con: sudo apt install xdotool")
        raise SystemExit(1)
    root = tk.Tk()
    app = SugarTouch(root)
    try:
        root.mainloop()
    finally:
        app.release_all()
