"""Lightweight HistoryManager for undo/redo.

Stores entries as either PNG bytes (preferred) or raw numpy arrays.
Provides push/undo/redo/clear APIs that return decoded images for the UI.
"""
from typing import Optional, Dict, Any
from . import image_processing as ip

class HistoryManager:
    def __init__(self, max_len: int = 30, preview_max: int = 800):
        self.max_len = max_len
        self.preview_max = preview_max
        self.history = []  # list of entries
        self.index = -1

    def clear(self):
        self.history = []
        self.index = -1

    def _make_entry(self, img) -> Dict[str, Any]:
        if img is None:
            return {'bytes': None, 'raw': None, 'full': False}
        try:
            b = ip.encode_image_to_png_bytes(img)
            entry = {'bytes': b, 'raw': None, 'full': False}
        except Exception:
            entry = {'bytes': None, 'raw': img.copy(), 'full': False}
        try:
            h, w = img.shape[:2]
            if max(w, h) > self.preview_max:
                entry['full'] = True
        except Exception:
            pass
        return entry

    def push(self, img) -> None:
        entry = self._make_entry(img)
        if entry is None:
            return
        # truncate future if we undid
        if self.index < len(self.history) - 1:
            self.history = self.history[: self.index + 1]
        self.history.append(entry)
        # limit length
        if len(self.history) > self.max_len:
            self.history = self.history[-self.max_len:]
        self.index = len(self.history) - 1

    def _decode_entry(self, entry):
        if entry is None:
            return None
        if entry.get('bytes'):
            try:
                return ip.decode_png_bytes_to_image(entry['bytes'])
            except Exception:
                return None
        return entry.get('raw')

    def undo(self) -> Optional[Dict[str, Any]]:
        if self.index <= 0:
            return None
        self.index -= 1
        return self.history[self.index]

    def redo(self) -> Optional[Dict[str, Any]]:
        if self.index >= len(self.history) - 1:
            return None
        self.index += 1
        return self.history[self.index]

    def current_entry(self) -> Optional[Dict[str, Any]]:
        if 0 <= self.index < len(self.history):
            return self.history[self.index]
        return None

    def decode_current(self):
        e = self.current_entry()
        return self._decode_entry(e) if e else None
