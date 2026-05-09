import os
import hashlib


def sha256_of_file(path, chunk_size=8192):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(chunk_size), b''):
            h.update(chunk)
    return h.hexdigest()


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)
    return path


def get_shard_dir(base_dir, kind, shard_idx):
    d = os.path.join(base_dir, kind, f'shard_{shard_idx:04d}')
    ensure_dir(d)
    return d
