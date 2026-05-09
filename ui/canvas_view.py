import customtkinter as ctk
import tkinter as tk
from core import previewer

def build_canvas_view(app, paned_parent):
    ui = app.ui
    ui.center_panel = ctk.CTkFrame(paned_parent, corner_radius=0, fg_color="#101010")
    paned_parent.add(ui.center_panel, stretch='always')

    ui.view_mode_frame = ctk.CTkFrame(ui.center_panel, fg_color="transparent")
    ui.view_mode_frame.pack(fill=tk.X, padx=15, pady=(10, 0))

    ctk.CTkLabel(ui.view_mode_frame, text="VIEW MODE:", font=('', 10, 'bold'), text_color="#666").pack(side=tk.LEFT)

    ui.view_mode_switch = ctk.CTkSegmentedButton(
        ui.view_mode_frame,
        values=["Original", "Processed"],
        variable=ui.view_mode_var,
        command=lambda v: update_display(app),
        height=30
    )
    ui.view_mode_switch.pack(side=tk.LEFT, padx=10)

    ui.main_canvas = tk.Canvas(ui.center_panel, bg="#101010", highlightthickness=0, bd=0)
    ui.main_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    ui.gallery_container = ctk.CTkFrame(ui.center_panel, height=160, corner_radius=12, fg_color="#1a1a1a")
    ui.gallery_container.pack(fill=tk.X, padx=10, pady=10)

    ctk.CTkLabel(ui.gallery_container, text="RECENT IMAGES / FILMSTRIP",
                  font=('', 9, 'bold'), text_color="#555").pack(anchor="w", padx=15, pady=(5,0))

    ui.gallery_scroll = ctk.CTkScrollableFrame(ui.gallery_container, orientation="horizontal",
                                               height=110, fg_color="transparent")
    ui.gallery_scroll.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    return ui.center_panel

def update_display(app):
    # FIX ROOT CAUSE Ở ĐÂY: Sửa "if not" thành "is None" để tránh lỗi NumPy Array Ambiguous Truth Value
    if app.ctx.img_orig is None:
        return

    mode = app.ui.view_mode_var.get()

    # Bọc Try-Except để đảm bảo không bị crash app nếu previewer có lỗi
    try:
        if mode == "Original":
            previewer.show_original(app.ui)
        else:
            previewer.show_processed(app.ui)
    except Exception as e:
        print(f"Lỗi hiển thị ảnh trên Canvas: {e}")