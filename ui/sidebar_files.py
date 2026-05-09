import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
from core import app_actions as actions

def build_file_panel(app, paned_parent):
    ctx, ui = app.ctx, app.ui

    file_panel = ctk.CTkFrame(paned_parent, corner_radius=0, fg_color="#1e1e1e")
    paned_parent.add(file_panel, minsize=220)

    ctk.CTkLabel(file_panel, text="EXPLORER", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=15)

    ctx.files_folder_display_var = tk.StringVar(value="No folder selected")
    path_entry = ctk.CTkEntry(file_panel, textvariable=ctx.files_folder_display_var,
                               font=('', 11), height=30, state="readonly")
    path_entry.pack(fill=tk.X, padx=15, pady=5)

    ctk.CTkButton(file_panel, text="Browse Folder", height=35, corner_radius=8,
                  command=lambda: actions.select_folder(ctx, ui)).pack(fill=tk.X, padx=15, pady=10)

    tree_container = ctk.CTkFrame(file_panel, fg_color="#252525", corner_radius=10)
    tree_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", background="#252525", foreground="#d4d4d4",
                    fieldbackground="#252525", borderwidth=0, font=('', 10), rowheight=30)
    style.map("Treeview", background=[('selected', '#1f538d')])

    # Định nghĩa màu sắc cho folder và file
    ui.file_tree = ttk.Treeview(tree_container, columns=("path",), show="tree", displaycolumns=())
    ui.file_tree.tag_configure('folder', foreground="#e67e22")
    ui.file_tree.tag_configure('file', foreground="#3498db")

    ui.file_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2, pady=2)

    ui.file_tree.bind("<Double-1>", lambda e: actions.on_file_double_click(ctx, ui, ui.file_tree))

    ctk.CTkButton(file_panel, text="Open Selected", fg_color="#3a3a3a", hover_color="#4a4a4a",
                  command=lambda: actions.open_selected_from_tree(ctx, ui, ui.file_tree)).pack(fill=tk.X, padx=15, pady=(10, 20))

    return file_panel