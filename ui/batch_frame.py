import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog # Fix Pylance tại đây

def build_batch_frame(app, parent):
    ui = app.ui
    batch_frame = ctk.CTkFrame(parent, corner_radius=10, fg_color="#252525")
    batch_frame.pack(fill=tk.X, pady=10, padx=5)

    ctk.CTkLabel(batch_frame, text="BATCH PROCESSING", font=('', 11, 'bold')).pack(pady=5)

    ui.batch_in_var = tk.StringVar()
    ui.batch_out_var = tk.StringVar()

    for var, lbl in [(ui.batch_in_var, "Input Folder"), (ui.batch_out_var, "Output Folder")]:
        f = ctk.CTkFrame(batch_frame, fg_color="transparent")
        f.pack(fill=tk.X, padx=10, pady=2)
        ctk.CTkEntry(f, textvariable=var, height=28).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0,5))
        ctk.CTkButton(f, text="...", width=30, height=28,
                       command=lambda v=var: v.set(filedialog.askdirectory() or v.get())).pack(side=tk.RIGHT)

    ui.batch_progress = ctk.CTkProgressBar(batch_frame)
    ui.batch_progress.pack(fill=tk.X, padx=10, pady=10)
    ui.batch_progress.set(0)

    ctk.CTkButton(batch_frame, text="RUN BATCH", fg_color="#2ecc71", hover_color="#27ae60").pack(fill=tk.X, padx=10, pady=(0, 10))