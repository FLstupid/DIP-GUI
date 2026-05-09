from . import image_processing as ip
import numpy as np
import tkinter as tk
from typing import Any

def safe_get(obj: Any, attr: str, default: Any = 0) -> Any:
    var = getattr(obj, attr, None)
    if var is not None and hasattr(var, 'get'):
        return var.get()
    return default

def _sobel_dispatch(img: np.ndarray, app: Any) -> np.ndarray:
    direction = str(safe_get(app, 'sobel_dir_var', 'x')).lower()
    k = 3
    if direction == 'x': return ip.high_pass_sobel(img, dx=1, dy=0, ksize=k)
    elif direction == 'y': return ip.high_pass_sobel(img, dx=0, dy=1, ksize=k)
    else:
        sx = ip.high_pass_sobel(img, dx=1, dy=0, ksize=k).astype(np.float32)
        sy = ip.high_pass_sobel(img, dx=0, dy=1, ksize=k).astype(np.float32)
        out = np.hypot(sx, sy)
        max_val = out.max()
        if max_val > 0: out = np.clip(out / max_val * 255.0, 0, 255)
        return out.astype(np.uint8)

def _custom_kernel(img: np.ndarray, app: Any) -> np.ndarray:
    txt_widget = getattr(app, 'kernel_text', None)
    if not txt_widget or not hasattr(txt_widget, 'get'): return img.copy()
    try:
        txt = txt_widget.get("1.0", tk.END).strip()
        if not txt: return img.copy()
        rows = [list(map(float, row.split())) for row in txt.splitlines() if row.strip()]
        return ip.custom_filter(img, rows)
    except Exception: return img.copy()

# ĐÃ SỬA: Đồng bộ tên biến 100% khớp với control_panel
OP_REGISTRY = {
    "None": {"func": lambda img, app: img.copy(), "ui_widgets": []},
    "Grayscale": {"func": lambda img, app: ip.to_grayscale(img), "ui_widgets": []},
    "Negative": {"func": lambda img, app: ip.negative(img), "ui_widgets": []},
    "Log Transform": {"func": lambda img, app: ip.log_transform(img, c=float(safe_get(app, 'log_var', 1.0))), "ui_widgets": ['log_label', 'log_scale']},
    "Gamma Correction": {"func": lambda img, app: ip.gamma_correction(img, gamma=float(safe_get(app, 'gamma_var', 1.0))), "ui_widgets": ['gamma_label', 'gamma_scale']},
    "Piecewise Linear": {"func": lambda img, app: ip.piecewise_linear(img, r1=int(safe_get(app, 'r1_var', 70)), s1=int(safe_get(app, 's1_var', 0)), r2=int(safe_get(app, 'r2_var', 140)), s2=int(safe_get(app, 's2_var', 255))), "ui_widgets": ['r1_label', 'r1_scale', 's1_label', 's1_scale', 'r2_label', 'r2_scale', 's2_label', 's2_scale']},
    "Histogram Equalize": {"func": lambda img, app: ip.histogram_equalization(img), "ui_widgets": []},
    "CLAHE": {"func": lambda img, app: ip.clahe_equalization(img, clipLimit=float(safe_get(app, 'clahe_var', 2.0))), "ui_widgets": ['clahe_label', 'clahe_scale']},
    "Brightness/Contrast": {"func": lambda img, app: ip.adjust_brightness_contrast(img, brightness=float(safe_get(app, 'bright_var', 0)), contrast=float(safe_get(app, 'contrast_var', 1.0))), "ui_widgets": ['bright_label', 'bright_scale', 'contrast_label', 'contrast_scale']},
    "Blur (Gaussian)": {"func": lambda img, app: ip.low_pass_gaussian(img, ksize=int(safe_get(app, 'blur_k_var', 3)), sigma=int(safe_get(app, 'blur_s_var', 0))), "ui_widgets": ['blur_k_label', 'blur_k_scale', 'blur_s_label', 'blur_s_scale']},
    "Median Filter": {"func": lambda img, app: ip.low_pass_median(img, ksize=int(safe_get(app, 'median_var', 3))), "ui_widgets": ['median_label', 'median_scale']},
    "Sharpen (Unsharp)": {"func": lambda img, app: ip.unsharp_mask(img, amount=float(safe_get(app, 'sharpen_var', 1.0))), "ui_widgets": ['sharpen_label', 'sharpen_scale']},
    "Sobel Edge": {"func": _sobel_dispatch, "ui_widgets": ['sobel_dir_label', 'sobel_dir_combo']},
    "Canny Edge": {"func": lambda img, app: ip.canny_edge(img, threshold1=int(safe_get(app, 'canny_t1_var', 100)), threshold2=int(safe_get(app, 'canny_t2_var', 200))), "ui_widgets": ['canny_t1_label', 'canny_t1_scale', 'canny_t2_label', 'canny_t2_scale']},
    "Custom Kernel": {"func": _custom_kernel, "ui_widgets": ['kernel_label', 'kernel_text', 'kernel_btn']}
}

def apply_op_from_registry(op_name: str, img: np.ndarray, app_instance: Any) -> np.ndarray:
    if img is None: return np.zeros((100, 100), dtype=np.uint8)
    func = OP_REGISTRY.get(op_name, OP_REGISTRY["None"])["func"]
    try:
        result = func(img, app_instance)
        if not isinstance(result, np.ndarray): result = np.array(result)
        if result.dtype != np.uint8: result = np.clip(result, 0, 255).astype(np.uint8)
        return result
    except Exception as e:
        print(f"[ERROR][Operations] Failed to apply {op_name}: {e}")
        return img.copy()