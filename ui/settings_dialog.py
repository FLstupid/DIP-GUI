import customtkinter as ctk
import tkinter as tk
from core.config_handler import save_config

class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent, ctx):
        super().__init__(parent)
        self.title("Preferences")
        self.geometry("450x320")
        self.ctx = ctx

        self.attributes("-topmost", True)
        self.grab_set() # Khóa tương tác cửa sổ chính
        self.focus_force()

        main_frame = ctk.CTkFrame(self, corner_radius=15)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text="System Appearance:", font=('', 12, 'bold')).pack(anchor="w", padx=20, pady=(10, 0))
        self.mode_menu = ctk.CTkOptionMenu(main_frame, values=["Dark", "Light"],
                                           command=lambda m: ctk.set_appearance_mode(m.lower()))
        self.mode_menu.pack(fill="x", padx=20, pady=10)
        self.mode_menu.set(ctk.get_appearance_mode().capitalize())

        ctk.CTkLabel(main_frame, text="Max Preview Size (px):", font=('', 12, 'bold')).pack(anchor="w", padx=20, pady=(10, 0))
        self.res_slider = ctk.CTkSlider(main_frame, from_=400, to=1600, number_of_steps=12)
        self.res_slider.pack(fill="x", padx=20, pady=10)
        self.res_slider.set(self.ctx.preview_max)

        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", side="bottom", pady=20, padx=20)

        ctk.CTkButton(btn_frame, text="Save", width=100, command=self._save).pack(side="right", padx=5)
        ctk.CTkButton(btn_frame, text="Cancel", width=100, fg_color="transparent", border_width=1, command=self.destroy).pack(side="right")

    def _save(self):
        self.ctx.preview_max = int(self.res_slider.get())
        save_config(self.ctx.config_path, {"appearance_mode": self.mode_menu.get().lower()})
        self.destroy()