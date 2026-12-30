#!/usr/bin/env python3
"""SugarTouch: floating touch controls for Minecraft Java on X11."""
import shutil
import subprocess
import tkinter as tk

APP = "SugarTouch"
KEYS = {
    "W": "w", "A": "a", "S": "s", "D": "d",
    "SPACE": "space", "SHIFT": "Shift_L", "CTRL": "Control_L",
    "E": "e", "Q": "q", "F": "f", "1": "1", "2": "2",
    "3": "3", "4": "4", "5": "5",
}


class SugarTouch:
    def __init__(self, root):
        self.root = root
        self.held = set()
        self.drag_origin = None
        root.title(APP)
        root.geometry("290x355+35+90")
        root.configure(bg="#101827")
        root.resizable(False, False)
        root.attributes("-topmost", True)
        root.attributes("-alpha", 0.94)
        root.overrideredirect(True)

        # An override-redirect window is not managed/focused like a normal app.
        # Widgets are non-focusable, so keyboard focus should remain on the game.
        try:
            root.focusmodel("passive")
            root.tk.call("wm", "attributes", root._w, "-type", "dock")
        except tk.TclError:
            pass

        header = tk.Frame(root, bg="#172943", height=36)
        header.pack(fill="x")
        title = tk.Label(header, text="  ✦ SUGAR TOUCH", bg="#172943",
                         fg="#7dd3fc", font=("DejaVu Sans", 10, "bold"),
                         takefocus=0)
        title.pack(side="left", pady=8)
        close = tk.Label(header, text="✕", bg="#172943", fg="#fca5a5",
                         font=("DejaVu Sans", 12, "bold"), padx=10,
                         takefocus=0)
        close.pack(side="right")
        close.bind("<Button-1>", lambda _e: self.shutdown())
        for widget in (header, title):
            widget.bind("<ButtonPress-1>", self.start_drag)
            widget.bind("<B1-Motion>", self.drag)

        tk.Label(root, text="Mantén pulsado para caminar / actuar",
                 bg="#101827", fg="#a7b4c8",
                 font=("DejaVu Sans", 8)).pack(fill="x", pady=(6, 3))

        body = tk.Frame(root, bg="#101827")
        body.pack(padx=10, pady=5, fill="both", expand=True)

        dpad = tk.Frame(body, bg="#101827")
        dpad.pack()
        self.add_button(dpad, "W", 0, 1, "W", 52, 44)
        self.add_button(dpad, "A", 1, 0, "A", 52, 44)
        self.add_button(dpad, "S", 1, 1, "S", 52, 44)
        self.add_button(dpad, "D", 1, 2, "D", 52, 44)

        actions = tk.Frame(body, bg="#101827")
        actions.pack(pady=8)
        self.add_button(actions, "SPACE", 0, 0, "SPACE", 112, 38)
        self.add_button(actions, "SHIFT", 0, 1, "SHIFT", 88, 38)

        actions2 = tk.Frame(body, bg="#101827")
        actions2.pack()
        for i, label in enumerate(("E", "Q", "F", "CTRL", "1", "2", "3", "4", "5")):
            self.add_button(actions2, label, i // 5, i % 5, label, 42, 34)

        footer = tk.Frame(root, bg="#101827")
        footer.pack(fill="x", padx=10, pady=(3, 10))
        tk.Button(footer, text="SOLTAR TODO", command=self.release_all,
                  takefocus=0, bg="#7f2938", fg="white", relief="flat",
                  activebackground="#a33b4d").pack(fill="x")

        root.bind("<Destroy>", self.on_destroy)
        root.protocol("WM_DELETE_WINDOW", self.shutdown)

    def add_button(self, parent, label, row, col, key, width, height):
        button = tk.Label(
            parent, text=label, width=max(2, width // 9),
            height=max(1, height // 20), bg="#263b58", fg="#f1f5f9",
            font=("DejaVu Sans", 9, "bold"), relief="raised", bd=2,
            takefocus=0
        )
        button.grid(row=row, column=col, padx=3, pady=3, sticky="nsew")
        button.bind("<ButtonPress-1>", lambda _e, k=key: self.press(k))
        button.bind("<ButtonRelease-1>", lambda _e, k=key: self.release(k))
        return button

    def send_key(self, action, key):
        # No --window here: xdotool's XTest events go to the currently focused
        # game window. Sending synthetic XSendEvent directly to an SDL window
        # is commonly ignored by Minecraft/LWJGL.
        subprocess.Popen(
            ["xdotool", action, key],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

    def press(self, key):
        if key not in self.held:
            self.held.add(key)
            self.send_key("keydown", KEYS[key])

    def release(self, key):
        if key in self.held:
            self.send_key("keyup", KEYS[key])
            self.held.discard(key)

    def release_all(self):
        for key in tuple(self.held):
            self.release(key)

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
        print("SugarTouch necesita xdotool: sudo apt install xdotool")
        raise SystemExit(1)
    root = tk.Tk()
    app = SugarTouch(root)
    try:
        root.mainloop()
    finally:
        app.release_all()
