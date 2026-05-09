from dataclasses import dataclass, field
import os
import tkinter as tk
from typing import Any
from .history import HistoryManager

@dataclass
class AppContext:
    # --- Đường dẫn hệ thống ---
    root_path: str = field(default_factory=lambda: os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    @property
    def config_path(self):
        return os.path.join(self.root_path, 'theme_config.json')

    @property
    def app_config_path(self):
        return os.path.join(self.root_path, 'app_config.json')

    # --- Trạng thái dữ liệu ảnh (Core Data) ---
    img_full: Any = None      # Ảnh gốc độ phân giải cao (numpy array)
    img_orig: Any = None      # Ảnh gốc đã resize để preview
    img_proc: Any = None      # Ảnh sau khi xử lý (hiển thị trên UI)

    # --- Quản lý Lịch sử (Tích hợp HistoryManager) ---
    history_manager: HistoryManager = field(default_factory=lambda: HistoryManager(max_len=30, preview_max=800))

    # --- Cấu hình hiển thị ---
    preview_max: int = 800
    live_preview_var: Any = None
    status_var: Any = None
    filename_var: Any = None

    # --- Biến điều khiển ---
    _last_history_push: float = 0.0
    _history_push_interval: float = 0.5

    def ensure_paths(self):
        """Đảm bảo thư mục gốc tồn tại."""
        if not os.path.exists(self.root_path):
            try:
                os.makedirs(self.root_path, exist_ok=True)
            except Exception:
                pass

    def clear_history(self):
        """Reset bộ nhớ lịch sử."""
        self.history_manager.clear()