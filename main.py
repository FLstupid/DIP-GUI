import os
import customtkinter as ctk
from typing import Optional
from core.app_context import AppContext
from core import app_actions as actions
from ui.main_window import MainWindow
from core.config_handler import load_config

class ImageApp:
    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.title("Image Processor Professional")
        self.ctx = AppContext()
        self.ctx.ensure_paths()
        self.ui: Optional[MainWindow] = None

        self._init_appearance()
        self.ui = MainWindow(self, root)

        try:
            actions.load_app_config(self.ctx)
        except: pass

        self._bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

    def _init_appearance(self):
        cfg_data = load_config(self.ctx.config_path)
        ctk.set_appearance_mode(cfg_data.get("appearance_mode", "dark"))
        ctk.set_default_color_theme(cfg_data.get("color_theme", "blue"))

    def _bind_shortcuts(self):
        self.root.bind("<Control-o>", lambda e: self.load_image())
        self.root.bind("<Control-s>", lambda e: self.save_image())
        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<Control-y>", lambda e: self.redo())
        self.root.bind("<F5>", lambda e: self.update_preview(force=True))
        self.root.bind("<Control-p>", lambda e: self.open_settings())

    def load_image(self, path=None):
        actions.load_image(self.ctx, self.ui, path)

    def save_image(self):
        actions.save_image(self.ctx, self.ui)

    def undo(self):
        actions.undo(self.ctx, self.ui)

    def redo(self):
        actions.redo(self.ctx, self.ui)

    def update_preview(self, force=False):
        actions.update_preview(self.ctx, self.ui, force=force)

    def open_settings(self):
        # Truyền đúng 2 tham số: root và ctx
        actions.open_settings(self.root, self.ctx)

    def open_batch(self):
        # Truyền đúng 1 tham số: root (vì PipelineDialog không dùng ctx)
        actions.open_pipeline_dialog(self.root)

    def on_exit(self):
        self.root.destroy()

def main():
    if os.name == 'nt':
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except: pass

    root = ctk.CTk()
    width, height = 1350, 850
    x = (root.winfo_screenwidth() - width) // 2
    y = (root.winfo_screenheight() - height) // 2
    root.geometry(f"{width}x{height}+{x}+{y}")
    root.minsize(1100, 700)

    ImageApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()