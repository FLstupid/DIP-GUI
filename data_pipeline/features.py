import cv2
import numpy as np


def _to_gray(img):
    if img is None:
        return None
    if img.ndim == 3:
        return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    return img


def color_hist(img, bins=32, normalize=True):
    """Compute per-channel color histogram and concatenate into 1D vector."""
    if img is None:
        return np.zeros((3 * bins,), dtype=np.float32)
    if img.ndim != 3:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    hists = []
    for ch in range(3):
        hist = cv2.calcHist([img], [ch], None, [bins], [0, 256]).flatten()
        if normalize:
            s = hist.sum()
            if s > 0:
                hist = hist / s
        hists.append(hist.astype(np.float32))
    return np.concatenate(hists)


def mean_std(img):
    """Return concatenated mean/std for each channel (or grayscale)."""
    if img is None:
        return np.zeros((6,), dtype=np.float32)
    if img.ndim == 2:
        m = float(np.mean(img))
        s = float(np.std(img))
        return np.array([m, s], dtype=np.float32)
    means = np.mean(img, axis=(0, 1)).astype(np.float32)
    stds = np.std(img, axis=(0, 1)).astype(np.float32)
    return np.concatenate([means, stds])


def gray_hist(img, bins=64, normalize=True):
    g = _to_gray(img)
    if g is None:
        return np.zeros((bins,), dtype=np.float32)
    hist = cv2.calcHist([g], [0], None, [bins], [0, 256]).flatten()
    if normalize:
        s = hist.sum()
        if s > 0:
            hist = hist / s
    return hist.astype(np.float32)


def edge_density(img, threshold1=100, threshold2=200):
    g = _to_gray(img)
    if g is None:
        return 0.0
    edges = cv2.Canny(g, int(threshold1), int(threshold2))
    return float(np.count_nonzero(edges)) / float(edges.size)


def grad_orientation_hist(img, bins=36, normalize=True):
    g = _to_gray(img)
    if g is None:
        return np.zeros((bins,), dtype=np.float32)
    g = g.astype(np.float32)
    dx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    dy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(dx, dy)
    ang = (np.degrees(np.arctan2(dy, dx)) % 360.0).astype(np.float32)
    hist, _ = np.histogram(ang, bins=bins, range=(0.0, 360.0), weights=mag)
    hist = hist.astype(np.float32)
    if normalize:
        s = hist.sum()
        if s > 0:
            hist = hist / s
    return hist


def extract_all(img, config=None):
    """Extract a set of features from the image according to config.

    config: dict with optional keys 'features' (list) and per-feature params.
    Returns dict mapping feature name -> numpy array.
    """
    if config is None:
        config = {}
    features = config.get('features', ['color_hist', 'mean_std', 'gray_hist', 'edge_density', 'grad_orientation_hist'])
    out = {}
    for f in features:
        if f == 'color_hist':
            bins = int(config.get('color_hist_bins', 32))
            out['color_hist'] = color_hist(img, bins=bins)
        elif f == 'mean_std':
            out['mean_std'] = mean_std(img)
        elif f == 'gray_hist':
            bins = int(config.get('gray_hist_bins', 64))
            out['gray_hist'] = gray_hist(img, bins=bins)
        elif f == 'edge_density':
            t1 = config.get('edge_t1', 100)
            t2 = config.get('edge_t2', 200)
            out['edge_density'] = np.array([edge_density(img, t1, t2)], dtype=np.float32)
        elif f == 'grad_orientation_hist':
            bins = int(config.get('grad_bins', 36))
            out['grad_orientation_hist'] = grad_orientation_hist(img, bins=bins)
    return out
