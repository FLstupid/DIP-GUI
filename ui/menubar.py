import tkinter as tk
from tkinter import messagebox

def build_menubar(app, root):
    menubar = tk.Menu(root)

    # --- 1. FILE MENU ---
    filemenu = tk.Menu(menubar, tearoff=0)
    filemenu.add_command(label="Open Image...", command=app.load_image, accelerator="Ctrl+O")
    filemenu.add_command(label="Save As...", command=app.save_image, accelerator="Ctrl+S")
    filemenu.add_separator()
    # Preferences vẫn được giữ ở đây theo tiêu chuẩn chung của Windows/Linux
    filemenu.add_command(label="Preferences...", command=app.open_settings, accelerator="Ctrl+,")
    filemenu.add_separator()
    filemenu.add_command(label="Exit", command=root.quit, accelerator="Alt+F4")
    menubar.add_cascade(label="File", menu=filemenu)

    # --- 2. EDIT MENU ---
    editmenu = tk.Menu(menubar, tearoff=0)
    editmenu.add_command(label="Undo", command=app.undo, accelerator="Ctrl+Z")
    editmenu.add_command(label="Redo", command=app.redo, accelerator="Ctrl+Y")
    menubar.add_cascade(label="Edit", menu=editmenu)

    # --- 3. VIEW MENU ---
    viewmenu = tk.Menu(menubar, tearoff=0)
    viewmenu.add_command(
        label="Toggle Fullscreen",
        command=lambda: root.attributes("-fullscreen", not root.attributes("-fullscreen")),
        accelerator="F11"
    )
    menubar.add_cascade(label="View", menu=viewmenu)

    # --- 4. IMAGE MENU ---
    imagemenu = tk.Menu(menubar, tearoff=0)
    imagemenu.add_command(label="Apply Current Effect", command=lambda: app.update_preview(force=True), accelerator="F5")
    menubar.add_cascade(label="Image", menu=imagemenu)

    # --- 5. TOOLS MENU ---
    toolsmenu = tk.Menu(menubar, tearoff=0)
    # Thêm Settings vào đây để dễ tìm thấy hơn
    toolsmenu.add_command(label="Settings", command=app.open_settings, accelerator="Ctrl+P")
    toolsmenu.add_separator()
    toolsmenu.add_command(label="Batch Processing...", command=app.open_batch, accelerator="Ctrl+B")
    menubar.add_cascade(label="Tools", menu=toolsmenu)

    # --- 6. HELP MENU ---
    helpmenu = tk.Menu(menubar, tearoff=0)
    helpmenu.add_command(label="About", command=lambda: messagebox.showinfo("About", "Image Processing GUI\nProfessional Edition v1.0"))
    menubar.add_cascade(label="Help", menu=helpmenu)

    root.config(menu=menubar)

    # ==========================================
    # ĐĂNG KÝ PHÍM TẮT (KEY BINDINGS) TRÊN ROOT
    # Lưu ý: Hàm bind luôn truyền 1 biến event ('e') vào hàm callback
    # ==========================================
    root.bind("<Control-o>", lambda e: app.load_image())
    root.bind("<Control-s>", lambda e: app.save_image())
    root.bind("<Control-z>", lambda e: app.undo())
    root.bind("<Control-y>", lambda e: app.redo())
    root.bind("<Control-p>", lambda e: app.open_settings())
    root.bind("<Control-,>", lambda e: app.open_settings())
    root.bind("<Control-b>", lambda e: app.open_batch())
    root.bind("<F5>", lambda e: app.update_preview(force=True))
    root.bind("<F11>", lambda e: root.attributes("-fullscreen", not root.attributes("-fullscreen")))

    # Để chắc chắn chữ in hoa cũng ăn phím (nếu người dùng đang bật CapsLock)
    root.bind("<Control-O>", lambda e: app.load_image())
    root.bind("<Control-S>", lambda e: app.save_image())
    root.bind("<Control-Z>", lambda e: app.undo())
    root.bind("<Control-Y>", lambda e: app.redo())
    root.bind("<Control-P>", lambda e: app.open_settings())
    root.bind("<Control-B>", lambda e: app.open_batch())

    return menubar