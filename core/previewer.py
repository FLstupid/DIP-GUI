from PIL import ImageTk
from . import image_processing as ip

def _render_to_canvases(ui, img_data, thumb_canvas_attr, thumb_tk_attr, main_tk_attr):
    """Hàm helper chung để render ảnh lên thumbnail và main canvas."""
    if img_data is None: return

    # Trích xuất đúng ctx từ giao diện ui
    ctx = ui.app.ctx if hasattr(ui, 'app') else ui.ctx

    # 1. Cập nhật Thumbnail (Phần này nếu bạn chưa dùng thì nó bỏ qua an toàn)
    if hasattr(ui, thumb_canvas_attr):
        try:
            pil_thumb = ip.to_pil(ip.resize_for_display(img_data, max_size=(240, 160)))
            if pil_thumb:
                setattr(ui, thumb_tk_attr, ImageTk.PhotoImage(pil_thumb))
                canvas = getattr(ui, thumb_canvas_attr)
                canvas.delete("all")
                canvas.create_image(0, 0, anchor="nw", image=getattr(ui, thumb_tk_attr))
        except Exception as e:
            print(f"[Previewer] Error updating thumbnail {thumb_canvas_attr}: {e}")

    # 2. Cập nhật Main Canvas (Đã fix lỗi tham chiếu ctx)
    if hasattr(ui, 'main_canvas'):
        try:
            cw, ch = ui.main_canvas.winfo_width(), ui.main_canvas.winfo_height()

            # Lấy preview_max an toàn, phòng hờ biến chưa khởi tạo
            preview_max = getattr(ctx, 'preview_max', 800)
            cw = preview_max if cw <= 1 else cw
            ch = preview_max if ch <= 1 else ch

            pil_main = ip.to_pil(ip.resize_for_display(img_data, max_size=(cw, ch), allow_upscale=True))
            if pil_main:
                # Lưu thẳng reference vào biến ui để chống bị Garbage Collector xóa mất ảnh
                setattr(ui, main_tk_attr, ImageTk.PhotoImage(pil_main))
                ui.main_canvas.delete("all")

                # Căn giữa ảnh trên Canvas
                x = max((cw - pil_main.width) // 2, 0)
                y = max((ch - pil_main.height) // 2, 0)
                ui.main_canvas.create_image(x, y, anchor="nw", image=getattr(ui, main_tk_attr))
        except Exception as e:
            print(f"[Previewer] Error updating main canvas: {e}")

def show_original(ui):
    # Trích xuất đúng ctx từ giao diện ui
    ctx = ui.app.ctx if hasattr(ui, 'app') else ui.ctx
    if ctx and getattr(ctx, 'img_orig', None) is not None:
        _render_to_canvases(ui, ctx.img_orig, 'orig_canvas', 'tk_orig', 'main_tk_orig')

def show_processed(ui):
    ctx = ui.app.ctx if hasattr(ui, 'app') else ui.ctx
    if ctx and getattr(ctx, 'img_proc', None) is not None:
        _render_to_canvases(ui, ctx.img_proc, 'proc_canvas', 'tk_proc', 'main_tk_proc')