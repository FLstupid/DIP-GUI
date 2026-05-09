import customtkinter as ctk
import tkinter as tk

def build_statusbar(app, parent):
    # Thanh trạng thái mỏng, phẳng
    status_frame = ctk.CTkFrame(parent, height=28, corner_radius=0, fg_color="#181818")
    status_frame.pack(fill=tk.X, side=tk.BOTTOM)

    app.ui.status_var = tk.StringVar(value="System Ready")
    app.ui.filename_var = tk.StringVar(value="")

    # Label dùng font nhỏ, tinh tế
    ctk.CTkLabel(status_frame, textvariable=app.ui.filename_var,
                 font=('', 11, 'italic'), text_color="#888888").pack(side=tk.LEFT, padx=20)

    ctk.CTkLabel(status_frame, textvariable=app.ui.status_var,
                 font=('', 11), text_color="#aaaaaa").pack(side=tk.RIGHT, padx=20)

    return status_frame