# ✨ Image Processing GUI

A lightweight Tkinter GUI for experimenting with image filters, color
transforms, and histogram operations — focused on fast feedback and
easy experimentation.

Features
- 🖱️ Load images via file picker or drag-and-drop
- ⚡ Real-time preview with adjustable parameters
- 🎚️ Common transforms: grayscale, blur, sharpen, edge detection
- 📈 Histogram equalization and contrast/brightness controls
- 💾 Save processed images as PNG/JPG/BMP

Quick Start

1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the application:

```powershell
python main.py
```

Basic Usage
- 🗂️ Click `Load Image` (or press `Ctrl+O`) and choose a file
- 🔧 Select an operation, adjust sliders, then click `Update Preview`
- 💾 Click `Save Image...` (or press `Ctrl+S`) to export the result

Packaging (Windows)

```powershell
pip install pyinstaller
.\tools\build_exe.bat
```

Project Layout
- `main.py` — application entrypoint
- `core/` — processing logic and operations
- `ui/` — Tkinter views and widgets
- `data_pipeline/` — dataset & IO helpers

Contributing
- Found a bug or want a feature? Open an issue or submit a PR.

Author
- NhutLTM

License
- This project is released under the MIT License — see `LICENSE`.

Credits
- Built with OpenCV, Pillow, and Tkinter.

