import customtkinter as ctk
import tkinter as tk
from core import app_actions as actions

def build_control_panel(app, paned_parent):
    ui, ctx = app.ui, app.ctx

    ui.cp_container = ctk.CTkFrame(paned_parent, width=320, corner_radius=0)
    paned_parent.add(ui.cp_container, minsize=300)

    # 1. HỆ THỐNG KHÓA / MỞ KHÓA GIAO DIỆN
    ui.interactive_elements = []
    def set_panel_state(state="normal"):
        for w in ui.interactive_elements:
            try: w.configure(state=state)
            except: pass
    ui.set_panel_state = set_panel_state
    ui.sync_labels = lambda: sync_labels(app)
    ui.reset_panel_ui = lambda apply=False: reset_panel_ui(app, apply)

    # --- THANH TOOLBAR Ở TRÊN CÙNG ---
    tool_bar = ctk.CTkFrame(ui.cp_container, height=30, fg_color="transparent")
    tool_bar.pack(fill=tk.X, padx=5, pady=(5, 0))

    # Nút RESET
    ui.btn_reset = ctk.CTkButton(
        tool_bar, text="↺ Reset", width=60, height=28, font=('', 11, 'bold'),
        fg_color="#e74c3c", hover_color="#c0392b", state="disabled", # Khóa mặc định
        command=lambda: reset_panel_ui(app, True)
    )
    ui.btn_reset.pack(side=tk.LEFT, padx=5)
    ui.interactive_elements.append(ui.btn_reset)

    ui.is_split_mode = False
    ui.btn_toggle_view = ctk.CTkButton(
        tool_bar, text="◫", width=30, height=30, font=('', 16, 'bold'),
        fg_color="transparent", hover_color="#333", text_color="#aaa",
        command=lambda: _toggle_layout(app)
    )
    ui.btn_toggle_view.pack(side=tk.RIGHT, padx=5)

    ui.tabs = ctk.CTkTabview(ui.cp_container, corner_radius=12)
    ui.t_adj = ui.tabs.add(" MASTER ADJUST ")
    ui.t_inf = ui.tabs.add(" INFO ")

    ui.split_pane = tk.PanedWindow(
        ui.cp_container, orient=tk.VERTICAL,
        bg="#7f8c8d", sashwidth=8, sashrelief=tk.RAISED, bd=0
    )

    ui.adjust_root = ctk.CTkFrame(ui.cp_container, fg_color="transparent")
    ui.info_root = ctk.CTkFrame(ui.cp_container, fg_color="transparent")

    _create_adjust_content(app)
    _create_info_content(app)

    _apply_layout(app)

    return ui.cp_container

def _toggle_layout(app):
    app.ui.is_split_mode = not app.ui.is_split_mode
    _apply_layout(app)

def _center_sash(ui):
    try:
        total_height = ui.split_pane.winfo_height()
        if total_height > 50:
            ui.split_pane.sash_place(0, 0, total_height // 2)
    except:
        pass

def _apply_layout(app):
    ui = app.ui
    ui.tabs.pack_forget()
    ui.split_pane.pack_forget()
    for pane in ui.split_pane.panes():
        ui.split_pane.remove(pane)

    ui.adjust_root.pack_forget()
    ui.info_root.pack_forget()

    if not ui.is_split_mode:
        ui.btn_toggle_view.configure(text="◫")
        ui.tabs.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        ui.adjust_root.pack(in_=ui.t_adj, fill=tk.BOTH, expand=True)
        ui.info_root.pack(in_=ui.t_inf, fill=tk.BOTH, expand=True)
    else:
        ui.btn_toggle_view.configure(text="🗂")
        ui.split_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        ui.split_pane.add(ui.adjust_root, stretch="always", minsize=100)
        ui.split_pane.add(ui.info_root, stretch="always", minsize=100)
        ui.cp_container.after(50, lambda: _center_sash(ui))

def _create_adjust_content(app):
    ui, ctx = app.ui, app.ctx

    ui.adjust_root.grid_columnconfigure(0, weight=1)
    ui.adjust_root.grid_rowconfigure(0, weight=1)

    ui.params_frame = ctk.CTkScrollableFrame(ui.adjust_root, corner_radius=0, fg_color="transparent")
    ui.params_frame.grid(row=0, column=0, sticky="nsew")

    ui.btn_apply = ctk.CTkButton(
        ui.adjust_root, text="✓ Apply Changes", font=('', 12, 'bold'),
        fg_color="#27ae60", hover_color="#2ecc71", height=32,
        command=lambda: [actions.update_preview(None, ui, force=True), check_apply_state(app)]
    )

    grp_preset = ctk.CTkFrame(ui.params_frame, fg_color="#1f538d", corner_radius=8)
    grp_preset.pack(fill=tk.X, padx=5, pady=5)
    ctk.CTkLabel(grp_preset, text="ALGORITHM PRESET", font=('', 11, 'bold')).pack(pady=2)

    ui.op_combo = ctk.CTkOptionMenu(
        grp_preset, values=["None", "Grayscale", "Negative", "Histogram Equalize", "Canny Edge", "Sobel Edge"],
        state="disabled", # Khóa mặc định
        command=lambda v: [actions.apply_preset_logic(v, ui, ctx), check_apply_state(app)]
    )
    ui.op_combo.pack(fill=tk.X, padx=10, pady=(0, 10))
    ui.interactive_elements.append(ui.op_combo)

    grp_color = ctk.CTkFrame(ui.params_frame, fg_color="#2b2b2b", corner_radius=8)
    grp_color.pack(fill=tk.X, padx=5, pady=5)
    ctk.CTkLabel(grp_color, text="EXPOSURE & COLOR", font=('', 11, 'bold'), text_color="#3498db").pack(pady=5)
    _init_color_group(app, grp_color)

    grp_enh = ctk.CTkFrame(ui.params_frame, fg_color="#2b2b2b", corner_radius=8)
    grp_enh.pack(fill=tk.X, padx=5, pady=5)
    ctk.CTkLabel(grp_enh, text="HISTOGRAM OPS", font=('', 11, 'bold'), text_color="#2ecc71").pack(pady=5)

    ui.he_var = tk.BooleanVar(value=False)
    chk = ctk.CTkCheckBox(grp_enh, text="Auto Equalize", variable=ui.he_var, state="disabled",
                          command=lambda: [actions.update_preview(ctx, ui), check_apply_state(app)])
    chk.pack(pady=5)
    ui.interactive_elements.append(chk)

    _make_sld(app, grp_enh, 'clahe', 'CLAHE Limit', 0.1, 10.0, 2.0)

    grp_filt = ctk.CTkFrame(ui.params_frame, fg_color="#2b2b2b", corner_radius=8)
    grp_filt.pack(fill=tk.X, padx=5, pady=5)
    ctk.CTkLabel(grp_filt, text="FILTERS & SMOOTH", font=('', 11, 'bold'), text_color="#e67e22").pack(pady=5)

    _make_sld(app, grp_filt, 'blur_k', 'Blur Size (k)', 1, 31, 1, steps=15)
    _make_sld(app, grp_filt, 'sharpen', 'Sharpening', 0.0, 5.0, 0.0)

    grp_edge = ctk.CTkFrame(ui.params_frame, fg_color="#2b2b2b", corner_radius=8)
    grp_edge.pack(fill=tk.X, padx=5, pady=5)
    ctk.CTkLabel(grp_edge, text="EDGE DETECTION", font=('', 11, 'bold'), text_color="#9b59b6").pack(pady=5)

    ui.edge_mode = ctk.CTkOptionMenu(grp_edge, values=["None", "Sobel", "Canny"], state="disabled",
                                     command=lambda v: [actions.update_preview(ctx, ui), check_apply_state(app)])
    ui.edge_mode.pack(fill=tk.X, padx=10, pady=5)
    ui.interactive_elements.append(ui.edge_mode)

    _make_sld(app, grp_edge, 'canny_t1', 'Canny T1', 0, 500, 100)
    _make_sld(app, grp_edge, 'canny_t2', 'Canny T2', 0, 500, 200)

def _create_info_content(app):
    ui = app.ui
    ui.info_root.grid_rowconfigure(0, weight=1)
    ui.info_root.grid_columnconfigure(0, weight=1)

    ui.info_scroll = ctk.CTkScrollableFrame(ui.info_root, fg_color="transparent")
    ui.info_scroll.grid(row=0, column=0, sticky="nsew")

    ui.info_details = ctk.CTkLabel(ui.info_scroll, text="No Image Loaded", font=('', 11, 'bold'), anchor="w", justify="left")
    ui.info_details.pack(fill="x", padx=10, pady=10)

    ctk.CTkLabel(ui.info_scroll, text="ORIGINAL HISTOGRAM", font=('', 10, 'bold'), text_color="#3498db").pack(anchor="w", padx=10)
    ui.hist_orig_lbl = tk.Label(ui.info_scroll, bg="#1a1a1a")
    ui.hist_orig_lbl.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(ui.info_scroll, text="PROCESSED HISTOGRAM", font=('', 10, 'bold'), text_color="#2ecc71").pack(anchor="w", padx=10)
    ui.hist_proc_lbl = tk.Label(ui.info_scroll, bg="#1a1a1a")
    ui.hist_proc_lbl.pack(fill="x", padx=10, pady=5)

# --- 2 CÔNG CỤ CHUẨN HÓA VÀ RESET GIAO DIỆN ---
def sync_labels(app):
    """Cập nhật lại nhãn text (Label) cho khớp với giá trị thanh trượt."""
    ui = app.ui
    defaults = ['bright', 'contrast', 'gamma', 'log', 'blur_k', 'sharpen', 'clahe', 'canny_t1', 'canny_t2']
    for name in defaults:
        var = getattr(ui, f"{name}_var", None)
        lbl = getattr(ui, f"{name}_label", None)
        if var and lbl:
            base_name = lbl.cget("text").split(":")[0]
            lbl.configure(text=f"{base_name}: {float(var.get()):.2f}")
    check_apply_state(app)

def reset_panel_ui(app, apply_preview=False):
    """Đưa toàn bộ thông số về mặc định sạch sẽ."""
    ui, ctx = app.ui, app.ctx
    if getattr(ui, 'op_combo', None): ui.op_combo.set("None")
    if getattr(ui, 'edge_mode', None): ui.edge_mode.set("None")
    if getattr(ui, 'he_var', None): ui.he_var.set(False)

    defaults = {
        'bright': 0, 'contrast': 1.0, 'gamma': 1.0, 'log': 1.0,
        'blur_k': 1, 'sharpen': 0.0, 'clahe': 2.0,
        'canny_t1': 100, 'canny_t2': 200
    }

    for name, def_val in defaults.items():
        var = getattr(ui, f"{name}_var", None)
        if var: var.set(def_val)

    sync_labels(app) # Cập nhật lại UI lập tức

    # Chỉ trigger xử lý ảnh nếu bấm bằng nút Reset trên UI
    if apply_preview and ctx.img_orig is not None:
        actions.update_preview(ctx, ui)

def check_apply_state(app):
    ui = app.ui
    has_changes = False
    if getattr(ui, 'op_combo', None) and ui.op_combo.get() != "None": has_changes = True
    if getattr(ui, 'he_var', None) and ui.he_var.get(): has_changes = True
    if getattr(ui, 'edge_mode', None) and ui.edge_mode.get() != "None": has_changes = True

    defaults = {
        'bright': 0, 'contrast': 1.0, 'gamma': 1.0, 'log': 1.0,
        'blur_k': 1, 'sharpen': 0.0, 'clahe': 2.0, 'canny_t1': 100, 'canny_t2': 200
    }

    for name, def_val in defaults.items():
        var = getattr(ui, f"{name}_var", None)
        if var and abs(var.get() - def_val) > 0.01:
            has_changes = True; break

    if has_changes:
        ui.btn_apply.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
    else:
        ui.btn_apply.grid_forget()

def _init_color_group(app, parent):
    _make_sld(app, parent, 'bright', 'Brightness', -100, 100, 0)
    _make_sld(app, parent, 'contrast', 'Contrast', 0.1, 3.0, 1.0)
    _make_sld(app, parent, 'gamma', 'Gamma', 0.1, 5.0, 1.0)
    _make_sld(app, parent, 'log', 'Log Scale', 1.0, 50.0, 1.0)

def _make_sld(app, parent, name, label, start, end, default, steps=None):
    ui = app.ui
    var = tk.DoubleVar(value=default)
    lbl = ctk.CTkLabel(parent, text=f"{label}: {default}", font=('', 10))
    lbl.pack(padx=10, anchor="w")

    def _upd(v):
        lbl.configure(text=f"{label}: {float(v):.2f}")
        actions.update_preview(None, ui)
        check_apply_state(app)

    slider = ctk.CTkSlider(parent, from_=start, to=end, variable=var, command=_upd, number_of_steps=steps, state="disabled") # Khóa mặc định
    slider.pack(fill=tk.X, padx=10, pady=(0, 10))

    setattr(ui, f"{name}_var", var)
    setattr(ui, f"{name}_label", lbl)
    setattr(ui, f"{name}_scale", slider)
    ui.interactive_elements.append(slider)