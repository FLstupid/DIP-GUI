import customtkinter as ctk
import tkinter as tk

class PipelineDialog(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title('Dataset Pipeline Pro')
        self.geometry('600x400')

        self.attributes("-topmost", True)
        self.grab_set() # Modal

        ctk.CTkLabel(self, text="Dataset Pipeline", font=('', 16, 'bold')).pack(pady=15)

        f = ctk.CTkFrame(self, corner_radius=12)
        f.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        for txt in ["Auto-Crop Faces", "Generate Masks", "Normalize Colors"]:
            ctk.CTkSwitch(f, text=txt).pack(anchor="w", padx=20, pady=10)

        self.p = ctk.CTkProgressBar(f)
        self.p.pack(fill=tk.X, padx=20, pady=20)
        self.p.set(0.3)

        ctk.CTkButton(self, text="Start", fg_color="#1f538d", command=None).pack(pady=10)