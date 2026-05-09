import customtkinter as ctk
import tkinter as tk
from . import sidebar_files as ui_sidebar, canvas_view as ui_canvas, \
             control_panel as ui_controls, menubar as ui_menubar, statusbar as ui_statusbar

class MainWindow:
    def __init__(self, app, root):
        self.app = app
        self.root = root
        self.app.ui = self

        self.view_mode_var = tk.StringVar(value="Original")
        ui_menubar.build_menubar(self.app, self.root)

        self.main_container = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self.work_area = tk.PanedWindow(self.main_container, orient=tk.HORIZONTAL,
                                        bg="#1a1a1a", sashwidth=4, borderwidth=0)
        self.work_area.pack(fill=tk.BOTH, expand=True)

        ui_sidebar.build_file_panel(self.app, self.work_area)
        ui_canvas.build_canvas_view(self.app, self.work_area)
        ui_controls.build_control_panel(self.app, self.work_area)

        ui_statusbar.build_statusbar(self.app, self.main_container)

        self.root.after(100, lambda: self.work_area.sash_place(0, 260, 0))

    def refresh_canvases(self):
        from ui.canvas_view import update_display
        update_display(self.app)