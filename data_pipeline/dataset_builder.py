import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import numpy as np

try:
    from . import features as dp_features
    from . import data_io as dp_io
    from . import utils as dp_utils
except Exception:
    import features as dp_features
    import data_io as dp_io
    import utils as dp_utils

from ..core import image_processing as ip

def process_one_image(args):
    """Giữ nguyên logic cực tốt của bạn, không thay đổi thuật toán."""
    idx, file_path, out_dir, shard_size, features_list, resize_for_features, copy_resized = args
    try:
        img = ip.load_image(file_path)
    except Exception as e:
        return {'error': f'load_error: {e}', 'path': file_path}

    img_for_features = img
    if resize_for_features:
        try:
            img_for_features = ip.create_preview(img, max_dim=int(resize_for_features))
        except Exception:
            img_for_features = img

    cfg = {'features': features_list}
    feats = dp_features.extract_all(img_for_features, cfg)
    for k in list(feats.keys()):
        feats[k] = np.asarray(feats[k])

    sha = dp_utils.sha256_of_file(file_path)
    shard_idx = int(idx) // int(shard_size)
    feat_dir = dp_utils.get_shard_dir(out_dir, 'features', shard_idx)
    feat_path = os.path.join(feat_dir, f'{sha}.npz')
    meta = {'image_id': sha, 'orig_path': file_path, 'width': int(img.shape[1]), 'height': int(img.shape[0]), 'shard': shard_idx}

    try:
        dp_io.save_feature_npz(feat_path, feats, meta=meta)
    except Exception as e:
        return {'error': f'save_feature_error: {e}', 'path': file_path}

    image_out = ''
    if copy_resized:
        try:
            img_dir = dp_utils.get_shard_dir(out_dir, 'images', shard_idx)
            ext = os.path.splitext(file_path)[1].lower() or '.png'
            image_out = os.path.join(img_dir, f'{sha}{ext}')
            ip.save_image_fast(image_out, img_for_features)
        except Exception:
            image_out = ''

    return {
        'image_id': sha, 'orig_path': file_path, 'width': int(img.shape[1]),
        'height': int(img.shape[0]), 'sha256': sha, 'shard': shard_idx,
        'feature_path': feat_path, 'image_path': image_out, 'timestamp': time.time()
    }


class DatasetBuilder:
    def __init__(self, shard_size=1000, workers=4, features=None, resize_for_features=None, copy_resized_images=False):
        self.shard_size = int(shard_size)
        self.workers = int(workers)
        self.features = features or ['color_hist', 'mean_std', 'gray_hist', 'edge_density', 'grad_orientation_hist']
        self.resize_for_features = resize_for_features
        self.copy_resized_images = copy_resized_images

    def build_from_folder(self, input_dir, out_dir, overwrite=False, on_progress=None, cancel_event=None):
        input_dir = os.path.abspath(input_dir)
        out_dir = os.path.abspath(out_dir)

        # Quét file bằng os.scandir nhanh hơn glob rất nhiều với thư mục lớn
        files = []
        valid_exts = {'.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff'}
        for entry in os.scandir(input_dir):
            if entry.is_file() and os.path.splitext(entry.name)[1].lower() in valid_exts:
                files.append(entry.path)
        files.sort()

        if not files:
            raise FileNotFoundError('No image files found in input folder')

        manifest_dir = os.path.join(out_dir, 'manifests')
        os.makedirs(manifest_dir, exist_ok=True)
        manifest_path = os.path.join(manifest_dir, 'manifest.csv')
        errors_log = os.path.join(manifest_dir, 'errors.log')

        total = len(files)
        processed = 0
        cancel_event = cancel_event or threading.Event()

        # Xác định các cột cho CSV Manifest
        fieldnames = ['image_id', 'orig_path', 'width', 'height', 'sha256', 'shard', 'feature_path', 'image_path', 'timestamp']

        # KHỞI TẠO WRITER: Mở file 1 lần duy nhất ở luồng chính
        manifest_writer = dp_io.ManifestWriter(manifest_path, fieldnames)

        try:
            with ThreadPoolExecutor(max_workers=max(1, self.workers)) as ex:
                futures = []
                for i, p in enumerate(files):
                    if cancel_event.is_set(): break
                    fut = ex.submit(process_one_image, (i, p, out_dir, self.shard_size, self.features, self.resize_for_features, self.copy_resized_images))
                    futures.append(fut)

                for fut in as_completed(futures):
                    if cancel_event.is_set(): break
                    try:
                        res = fut.result()
                    except Exception as e:
                        with open(errors_log, 'a', encoding='utf-8') as ef: ef.write(f"worker_exception: {e}\n")
                        if on_progress: on_progress(processed, total, {'error': str(e)})
                        continue

                    if res is None: continue

                    if 'error' in res:
                        with open(errors_log, 'a', encoding='utf-8') as ef: ef.write(f"{res.get('path')}: {res.get('error')}\n")
                        if on_progress: on_progress(processed, total, res)
                    else:
                        # GHI FILE: Nhanh như chớp vì file đã được mở sẵn
                        manifest_writer.write_row(res)
                        processed += 1
                        if on_progress: on_progress(processed, total, res)

        finally:
            # Đảm bảo file CSV luôn được đóng đàng hoàng dù có lỗi hay bị cancel
            manifest_writer.close()

        if cancel_event.is_set():
            for fut in futures: fut.cancel()

        return {'manifest': manifest_path, 'errors': errors_log}