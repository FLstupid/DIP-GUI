import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk, ImageOps
import numpy as np
from . import image_processing as ip

# ==========================================
# 1. NẠP ẢNH & QUẢN LÝ TRẠNG THÁI
# ==========================================

def load_image(ctx, ui, path=None, add_to_strip=True):
    if not path:
        path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", ("*.jpg", "*.jpeg", "*.png", "*.bmp", "*.webp")),
                ("All files", "*.*")
            ]
        )
    if not path: return
    ctx.current_path = path

    def _worker():
        try:
            full_img = ip.load_image(path)
            # Dùng getattr để lấy preview_max dự phòng, tránh lỗi chưa init
            max_size = getattr(ctx, 'preview_max', 800)
            preview_img = ip.resize_for_display(full_img, max_size=(max_size, max_size))
            ui.root.after(0, lambda: _update_ui_after_load(ctx, ui, path, full_img, preview_img, add_to_strip))
        except Exception as e:
            ui.root.after(0, lambda: messagebox.showerror("Load Error", str(e)))
    threading.Thread(target=_worker, daemon=True).start()

def _update_ui_after_load(ctx, ui, path, full_img, preview_img, add_to_strip):
    ctx.img_full, ctx.img_orig = full_img, preview_img

    # 1. MỞ KHÓA PANEL (Enable) VÌ ĐÃ CÓ ẢNH!
    if hasattr(ui, 'set_panel_state'):
        ui.set_panel_state("normal")

    if not hasattr(ui, '_gallery_states'): ui._gallery_states = {}
    state = ui._gallery_states.get(path)

    if state:
        ui.view_mode_var.set("Processed")
        ui.op_combo.set(state.get('operation', 'None'))
        for var_name, value in state.get('params', {}).items():
            var = getattr(ui, var_name, None)
            if var: var.set(value)

        # Đồng bộ nhãn text của slider theo state cũ
        if hasattr(ui, 'sync_labels'): ui.sync_labels()
        update_preview(ctx, ui)
    else:
        ui.view_mode_var.set("Original")
        _reset_ui_params(ui) # Giao phó cho hệ thống reset mới

        ctx.img_proc = preview_img.copy()
        ui.refresh_canvases()
        update_info_panel(ctx, ui)

    if hasattr(ui, 'filename_var'): ui.filename_var.set(os.path.basename(path))
    ctx.clear_history()
    if add_to_strip: add_to_gallery_unique(ctx, ui, preview_img, path)
    if hasattr(ui, 'status_var'): ui.status_var.set(f"Viewing: {os.path.basename(path)}")

def _reset_ui_params(ui):
    # Dùng chung cơ chế reset chuyên sâu của control_panel
    # (Đảm bảo số trên nhãn label cũng tự động nhảy về mặc định)
    if hasattr(ui, 'reset_panel_ui'):
        ui.reset_panel_ui()

# ==========================================
# 2. XỬ LÝ ẢNH (PIPELINE)
# ==========================================

def update_preview(ctx, ui, force=False):
    if ctx.img_orig is None: return
    try:
        ui.view_mode_var.set("Processed")
        temp = ctx.img_orig.copy()
        preset = ui.op_combo.get()

        if preset == "Grayscale": temp = ip.to_grayscale(temp)
        elif preset == "Negative": temp = ip.negative(temp)

        temp = ip.adjust_brightness_contrast(temp, ui.bright_var.get(), ui.contrast_var.get())
        if ui.gamma_var.get() != 1.0: temp = ip.gamma_correction(temp, ui.gamma_var.get())
        if ui.log_var.get() > 1.0: temp = ip.log_transform(temp, ui.log_var.get())

        if ui.he_var.get() or preset == "Histogram Equalize":
            temp = ip.histogram_equalization(temp)

        k = int(ui.blur_k_var.get())
        if k > 1: temp = ip.low_pass_gaussian(temp, ksize=k if k % 2 != 0 else k+1)
        if ui.sharpen_var.get() > 0:
            temp = ip.unsharp_mask(temp, amount=ui.sharpen_var.get())

        mode = ui.edge_mode.get()
        if mode == "Sobel": temp = ip.high_pass_sobel(temp)
        elif mode == "Canny":
            temp = ip.canny_edge(temp, ui.canny_t1_var.get(), ui.canny_t2_var.get())

        ctx.img_proc = temp
        _save_state(ctx, ui)

        if force:
            ctx.history_manager.push(temp)
            ctx.img_orig = temp.copy()
            ui.op_combo.set("None")
            _reset_ui_params(ui)
            if hasattr(ui, 'status_var'): ui.status_var.set("Applied successfully")

        ui.refresh_canvases()
        update_info_panel(ctx, ui)

    except Exception as e: print(f"Pipeline Error: {e}")

def undo(ctx, ui):
    entry = ctx.history_manager.undo()
    if entry:
        restored_img = ctx.history_manager._decode_entry(entry)
        ctx.img_proc = restored_img.copy()
        ctx.img_orig = restored_img.copy()

        ui.op_combo.set("None")
        _reset_ui_params(ui)

        ui.refresh_canvases()
        update_info_panel(ctx, ui)
        if hasattr(ui, 'status_var'): ui.status_var.set("Undo")

def redo(ctx, ui):
    entry = ctx.history_manager.redo()
    if entry:
        restored_img = ctx.history_manager._decode_entry(entry)
        ctx.img_proc = restored_img.copy()
        ctx.img_orig = restored_img.copy()

        ui.op_combo.set("None")
        _reset_ui_params(ui)

        ui.refresh_canvases()
        update_info_panel(ctx, ui)
        if hasattr(ui, 'status_var'): ui.status_var.set("Redo")

def _save_state(ctx, ui):
    if not ctx.current_path: return
    params = {a: getattr(ui, a).get() for a in dir(ui) if a.endswith('_var') and isinstance(getattr(ui, a), (tk.Variable, ctk.Variable))}
    ui._gallery_states[ctx.current_path] = {'operation': ui.op_combo.get(), 'params': params}

def apply_preset_logic(v, ui, ctx):
    ui.view_mode_var.set("Processed")
    ui.he_var.set(v == "Histogram Equalize")
    if "Edge" in v: ui.edge_mode.set(v.split()[0])
    update_preview(ctx, ui)

# ==========================================
# 3. HỆ THỐNG (Gallery, Explorer, Info)
# ==========================================

def add_to_gallery_unique(ctx, ui, img, path):
    if not hasattr(ui, '_gallery_path_set'): ui._gallery_path_set = set()
    if path in ui._gallery_path_set: return
    ui._gallery_path_set.add(path)

    # FIX: Try-catch khi convert PIL tránh lỗi làm sập luồng hiển thị
    try:
        thumb = ImageTk.PhotoImage(ImageOps.fit(Image.fromarray(img), (100, 75), Image.Resampling.LANCZOS))
    except Exception as e:
        print(f"Thumbnail Error: {e}")
        return

    f = ctk.CTkFrame(ui.gallery_scroll, fg_color="transparent")
    f.pack(side="left", padx=5)

    ctk.CTkButton(f, image=thumb, text="", width=100, height=75, corner_radius=8,
                  command=lambda: load_image(ctx, ui, path, False)).pack()

    ctk.CTkButton(f, text="✕", width=20, height=20, fg_color="#442222",
                  command=lambda p=path, fr=f: [ui._gallery_path_set.remove(p), fr.destroy()]).place(x=75, y=5)

    if not hasattr(ui, '_gallery_refs'): ui._gallery_refs = []
    ui._gallery_refs.append(thumb)

def select_folder(ctx, ui):
    p = filedialog.askdirectory()
    if not p: return
    ui.file_tree.delete(*ui.file_tree.get_children())
    root = ui.file_tree.insert('', 'end', text=os.path.basename(p), values=(p,), open=True)
    _fill_tree(ui.file_tree, root, p)

def _fill_tree(tree, node, p):
    try:
        for i in sorted(os.listdir(p)):
            full = os.path.join(p, i)
            if os.path.isdir(full):
                n = tree.insert(node, 'end', text=f"📁 {i}", values=(full,))
                _fill_tree(tree, n, full)
            elif i.lower().endswith(('.jpg','.png','.jpeg', '.bmp', '.webp')): # Bổ sung thêm format ở Explorer
                tree.insert(node, 'end', text=f"🖼 {i}", values=(full,))
    except: pass

def open_selected_from_tree(ctx, ui, tree):
    sel = tree.selection()
    if sel: load_image(ctx, ui, tree.item(sel[0])['values'][0])

def on_file_double_click(ctx, ui, tree): open_selected_from_tree(ctx, ui, tree)

def update_info_panel(ctx, ui):
    if ctx.img_full is None: return
    if hasattr(ui, 'info_details'):
        h, w = ctx.img_full.shape[:2]
        ui.info_details.configure(text=f"Dimensions: {w} x {h} px\nFile: {ui.filename_var.get()}")
    if hasattr(ui, 'hist_orig_lbl'): _render_hist(ctx.img_orig, ui.hist_orig_lbl)
    if hasattr(ui, 'hist_proc_lbl'): _render_hist(ctx.img_proc, ui.hist_proc_lbl)

def _render_hist(img, lbl):
    vis = ip.compute_histogram_image(img, size=(280, 180))
    if vis is not None:
        tk_img = ImageTk.PhotoImage(Image.fromarray(vis))
        lbl.configure(image=tk_img); setattr(lbl, 'image', tk_img)

def save_image(ctx, ui):
    if ctx.img_proc is None: return
    path = filedialog.asksaveasfilename(defaultextension=".png")
    if not path: return
    ip.save_image_fast(path, ctx.img_proc)
    messagebox.showinfo("Success", "Saved!")

def open_settings(root, ctx):
    from ui.settings_dialog import SettingsDialog
    SettingsDialog(root, ctx)

def open_pipeline_dialog(root, ctx=None):
    from ui.pipeline_ui import PipelineDialog
    PipelineDialog(root)

def load_app_config(ctx):
    from core.config_handler import load_app_config as load_cfg
    config = load_cfg(ctx.app_config_path)
    ctx.preview_max = config.get('preview_max', 800)