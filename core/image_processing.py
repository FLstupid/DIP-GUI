import os
import cv2
import numpy as np
from PIL import Image, ImageDraw

# ==========================================
# 1. I/O & TIỆN ÍCH (HELPER FUNCTIONS)
# ==========================================

def load_image(path):
    img_bgr = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    if img_bgr is None: raise FileNotFoundError(path)
    if img_bgr.ndim == 3:
        if img_bgr.shape[2] == 4: img_bgr = cv2.cvtColor(img_bgr, cv2.COLOR_BGRA2BGR)
        return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return img_bgr

def to_grayscale(img):
    if img.ndim == 2: return img
    return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

def to_pil(img):
    """Cần thiết cho previewer.py hiển thị lên Tkinter Canvas"""
    if img is None: return None
    if img.dtype != np.uint8:
        img = np.clip(img, 0, 255).astype(np.uint8)
    return Image.fromarray(img)

def resize_for_display(img, max_size=(600, 600), allow_upscale=False):
    """Cần thiết cho previewer.py tính toán khung hình"""
    if img is None: return None
    h, w = img.shape[:2]
    max_w, max_h = max_size
    scale = min(max_w / max(w, 1), max_h / max(h, 1))

    if not allow_upscale: scale = min(scale, 1.0)
    if abs(scale - 1.0) < 1e-9: return img

    new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))
    return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

def create_preview(img, max_dim=800):
    return resize_for_display(img, (max_dim, max_dim), allow_upscale=False)

def save_image_fast(path, img, quality=95):
    if img is None: raise ValueError('No image to save')
    if img.dtype != np.uint8: img = np.clip(img, 0, 255).astype(np.uint8)

    bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR) if img.ndim == 3 else img
    ext = os.path.splitext(path)[1].lower()
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality] if ext in ('.jpg', '.jpeg') else []

    success, buf = cv2.imencode(ext if ext else '.png', bgr, encode_param)
    if not success: raise RuntimeError('Failed to encode image')
    with open(path, 'wb') as f: f.write(buf.tobytes())

# --- Tiện ích chuyển đổi Byte (Dùng cho History Undo/Redo) ---
def encode_image_to_png_bytes(img):
    if img is None: return None
    bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR) if img.ndim == 3 else img
    success, buf = cv2.imencode('.png', bgr)
    if not success: raise RuntimeError('Failed to encode')
    return buf.tobytes()

def decode_png_bytes_to_image(b):
    if b is None: return None
    arr = np.frombuffer(b, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
    if img is None: raise RuntimeError('Failed to decode')
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB) if img.ndim == 3 else img

def compute_histogram_image(img, size=(256, 100)):
    """Vẽ Histogram trả về numpy array cho UI"""
    if img is None: return None
    gray = to_grayscale(img)
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
    hist = hist / (hist.max() + 1e-9)
    w, h = size
    canvas = Image.new("RGB", (w, h), (34, 34, 34))
    draw = ImageDraw.Draw(canvas)
    for x in range(256):
        x_pos = int(x * (w / 256.0))
        bar_h = int(hist[x] * h)
        draw.line([(x_pos, h), (x_pos, h - bar_h)], fill=(100, 200, 255))
    return np.array(canvas)

# ==========================================
# 2. XỬ LÝ ĐIỂM ẢNH (POINT PROCESSING)
# ==========================================

def negative(img):
    return 255 - img

def log_transform(img, c=1.0):
    out = float(c) * np.log1p(img.astype(np.float32))
    cv2.normalize(out, out, 0, 255, cv2.NORM_MINMAX)
    return out.astype(np.uint8)

def gamma_correction(img, gamma=1.0):
    if gamma == 1.0: return img
    inv_gamma = 1.0 / max(float(gamma), 1e-5)
    lut = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype(np.uint8)
    return cv2.LUT(img, lut)

def piecewise_linear(img, r1=70, s1=0, r2=140, s2=255):
    lut = np.zeros(256, dtype=np.uint8)
    for r in range(256):
        if r <= r1: lut[r] = (s1 / r1) * r if r1 > 0 else s1
        elif r <= r2: lut[r] = s1 + ((s2 - s1) / (r2 - r1)) * (r - r1) if r2 != r1 else s1
        else: lut[r] = s2 + ((255 - s2) / (255 - r2)) * (r - r2) if r2 != 255 else s2
    return cv2.LUT(img, lut)

def histogram_equalization(img):
    if img.ndim == 2: return cv2.equalizeHist(img)
    ycrcb = cv2.cvtColor(img, cv2.COLOR_RGB2YCrCb)
    ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2RGB)

def clahe_equalization(img, clipLimit=2.0, tileGridSize=(8, 8)):
    clahe = cv2.createCLAHE(clipLimit=float(clipLimit), tileGridSize=tileGridSize)
    if img.ndim == 2: return clahe.apply(img)
    ycrcb = cv2.cvtColor(img, cv2.COLOR_RGB2YCrCb)
    ycrcb[:, :, 0] = clahe.apply(ycrcb[:, :, 0])
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2RGB)

def adjust_brightness_contrast(img, brightness=0.0, contrast=1.0):
    return cv2.convertScaleAbs(img, alpha=float(contrast), beta=float(brightness))

def adjust_saturation(img, saturation=1.0):
    if img.ndim == 2: return img
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 1] *= float(saturation)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)

def threshold_image(img, thresh=128, maxval=255, ttype='binary'):
    gray = to_grayscale(img)
    tt_map = {'binary': cv2.THRESH_BINARY, 'binary_inv': cv2.THRESH_BINARY_INV, 'truncate': cv2.THRESH_TRUNC, 'tozero': cv2.THRESH_TOZERO}
    tt = tt_map.get(ttype.lower(), cv2.THRESH_BINARY)
    _, th = cv2.threshold(gray, float(thresh), float(maxval), tt)
    return cv2.cvtColor(th, cv2.COLOR_GRAY2RGB) if img.ndim == 3 else th

# Alias cho dispatcher cũ (nếu có dùng)
apply_threshold = threshold_image

# ==========================================
# 3. LỌC KHÔNG GIAN (SPATIAL FILTERING)
# ==========================================

def low_pass_mean(img, ksize=3):
    k = max(1, int(ksize)) | 1
    return cv2.blur(img, (k, k))

def low_pass_gaussian(img, ksize=3, sigma=0):
    k = max(1, int(ksize)) | 1
    return cv2.GaussianBlur(img, (k, k), float(sigma))

def low_pass_median(img, ksize=3):
    k = max(1, int(ksize)) | 1
    return cv2.medianBlur(img, k)

def bilateral_filter(img, d=9, sigmaColor=75, sigmaSpace=75):
    return cv2.bilateralFilter(img, int(max(1, d)), float(sigmaColor), float(sigmaSpace))

def high_pass_sobel(img, dx=1, dy=0, ksize=3):
    gray = to_grayscale(img)
    k = max(1, int(ksize)) | 1
    sobel = cv2.Sobel(gray, cv2.CV_16S, dx, dy, ksize=k)
    abs_sobel = cv2.convertScaleAbs(sobel)
    return cv2.cvtColor(abs_sobel, cv2.COLOR_GRAY2RGB) if img.ndim == 3 else abs_sobel

def high_pass_laplacian(img, ksize=3):
    gray = to_grayscale(img)
    k = max(1, int(ksize)) | 1
    lap = cv2.Laplacian(gray, cv2.CV_16S, ksize=k)
    abs_lap = cv2.convertScaleAbs(lap)
    return cv2.cvtColor(abs_lap, cv2.COLOR_GRAY2RGB) if img.ndim == 3 else abs_lap

def prewitt_filter(img, axis='x'):
    kernel_x = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], dtype=np.float32)
    k = kernel_x if axis == 'x' else kernel_x.T
    gray = to_grayscale(img)
    filtered = cv2.filter2D(gray, cv2.CV_16S, k)
    abs_f = cv2.convertScaleAbs(filtered)
    return cv2.cvtColor(abs_f, cv2.COLOR_GRAY2RGB) if img.ndim == 3 else abs_f

def canny_edge(img, threshold1=100, threshold2=200):
    gray = to_grayscale(img)
    edges = cv2.Canny(gray, int(threshold1), int(threshold2))
    return cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB) if img.ndim == 3 else edges

def unsharp_mask(img, ksize=5, amount=1.0):
    k = max(1, int(ksize)) | 1
    blur = cv2.GaussianBlur(img, (k, k), 0)
    res = cv2.addWeighted(img, 1.0 + float(amount), blur, -float(amount), 0)
    return np.clip(res, 0, 255).astype(np.uint8)

def high_boost(img, ksize=5, boost=1.0):
    # Bản chất High-boost giống hệt Unsharp Mask, chỉ khác cách gọi tên tham số
    return unsharp_mask(img, ksize, boost)

def emboss(img):
    kernel = np.array([[0, -1, -1], [1, 0, -1], [1, 1, 0]], dtype=np.float32)
    gray = to_grayscale(img)
    res = cv2.filter2D(gray, -1, kernel) + 128
    res = np.clip(res, 0, 255).astype(np.uint8)
    return cv2.cvtColor(res, cv2.COLOR_GRAY2RGB) if img.ndim == 3 else res

def custom_filter(img, kernel):
    k = np.array(kernel, dtype=np.float32)
    if k.ndim != 2: raise ValueError("Kernel phải là mảng 2D")
    return cv2.filter2D(img, -1, k)

def negative_transform(img):
    """Hàm bổ sung để khớp với Pipeline trong app_actions"""
    return 255 - img