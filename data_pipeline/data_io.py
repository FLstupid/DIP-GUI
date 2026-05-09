import os
import json
import numpy as np
import csv

def save_feature_npz(path, features_dict, meta=None):
    """Save features dict and meta atomically as a compressed .npz file."""
    dirn = os.path.dirname(path) or '.'
    os.makedirs(dirn, exist_ok=True)
    meta = meta or {}
    meta_json = json.dumps(meta)

    import tempfile as _temp
    fd, tmp_path = _temp.mkstemp(suffix='.npz', dir=dirn)
    try:
        os.close(fd)
        np.savez_compressed(tmp_path, **features_dict, meta=meta_json)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except Exception:
            pass
        raise

def load_feature_npz(path):
    with np.load(path, allow_pickle=True) as f:
        meta = {}
        out = {}
        for k in f.files:
            if k == 'meta':
                try:
                    meta = json.loads(f[k].tolist())
                except Exception:
                    meta = f[k].tolist()
            else:
                out[k] = f[k]
    return out, meta

# BỎ HÀM append_manifest_row CŨ ĐI VÀ THAY BẰNG CLASS NÀY:
class ManifestWriter:
    """Quản lý ghi CSV hiệu suất cao (Mở 1 lần, ghi nhiều lần)."""
    def __init__(self, manifest_path, fieldnames):
        self.path = manifest_path
        self.fieldnames = fieldnames
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

        self.new_file = not os.path.exists(self.path)
        self.file = open(self.path, 'a', newline='', encoding='utf-8')
        self.writer = csv.DictWriter(self.file, fieldnames=self.fieldnames)

        if self.new_file:
            self.writer.writeheader()

    def write_row(self, row):
        self.writer.writerow(row)
        # Flush định kỳ để đảm bảo data không bị mất nếu app crash đột ngột
        self.file.flush()

    def close(self):
        if self.file and not self.file.closed:
            self.file.close()