import os
import json
from typing import Any, Dict, Optional, Union

def load_config(path: Union[str, os.PathLike]) -> Dict[str, Any]:
    """
    Đọc dữ liệu từ file cấu hình JSON một cách an toàn.
    Trả về dictionary trống nếu file không tồn tại hoặc lỗi.
    """
    if not path or not os.path.exists(path):
        return {}

    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, IOError) as e:
        print(f"[Config Error] Không thể đọc {path}: {e}")
        return {}
    except Exception as e:
        print(f"[Config Critical] Lỗi không xác định tại {path}: {e}")
        return {}

def save_config(path: Union[str, os.PathLike], data: Dict[str, Any]) -> bool:
    """
    Lưu Dictionary vào file cấu hình JSON với format đẹp (indent=4).
    Tự động tạo thư mục nếu cần. Trả về True nếu thành công.
    """
    if not path:
        return False

    try:
        # Tạo thư mục chứa file nếu chưa có
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[Config Error] Không thể lưu {path}: {e}")
        return False

# ==========================================
# CÁC HÀM CỤ THỂ CHO APP (MIGRATION ALIASES)
# ==========================================
# Giữ lại các tên này để không làm vỡ logic trong app_actions.py
load_app_config = load_config
save_app_config = save_config
load_theme_config = load_config
save_theme_config = save_config