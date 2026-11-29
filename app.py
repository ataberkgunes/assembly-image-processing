import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk, ImageOps
from io import BytesIO
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
EXECUTABLE = ROOT / "build" / "image_processing.exe"


class ImageProcessingApp:

    def __init__(self, root):
        self.root = root

        self.root.title("Assembly Image Processing")
        self.root.geometry("1200x800")
        self.root.minsize(950, 650)
        self.root.configure(bg="#161b22")

        self.original_image = None
        self.processed_image = None

        self.original_preview = None
        self.processed_preview = None

        self.operation = tk.StringVar(
            value="Negative Filter"
        )

        self.amount = tk.IntVar(value=50)

        self.status = tk.StringVar(
            value="Select an image to begin."
        )

        self.image_info = tk.StringVar(
            value="No image selected"
        )

        self.configure_style()
        self.create_widgets()

    def configure_style(self):
        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "TButton",
            font=("Segoe UI", 11),
            padding=10
        )

        style.configure(
            "TCombobox",
            font=("Segoe UI", 11),
            padding=6
        )

    def create_widgets(self):

        # Header

        tk.Label(
            self.root,
            text="ASSEMBLY IMAGE PROCESSING",
            font=("Segoe UI", 24, "bold"),
            bg="#161b22",
            fg="white"
        ).pack(pady=(22, 4))

        tk.Label(
            self.root,
            text="C | x86-64 Assembly | SSE2 SIMD",
            font=("Segoe UI", 12),
            bg="#161b22",
            fg="#8b949e"
        ).pack(pady=(0, 20))

        # Toolbar

        toolbar = tk.Frame(
            self.root,
            bg="#21262d"
        )

        toolbar.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ttk.Button(
            toolbar,
            text="Open Image",
            command=self.open_image
        ).pack(side="left", padx=10, pady=12)

        self.filter_box = ttk.Combobox(
            toolbar,
            textvariable=self.operation,
            values=[
                "Negative Filter",
                "Increase Brightness",
                "Decrease Brightness"
            ],
            state="readonly",
            width=22
        )

        self.filter_box.pack(
            side="left",
            padx=10
        )

        self.filter_box.bind(
            "<<ComboboxSelected>>",
            self.update_controls
        )

        ttk.Button(
            toolbar,
            text="Apply Filter",
            command=self.apply_filter
        ).pack(side="left", padx=10)

        ttk.Button(
            toolbar,
            text="Save Image",
            command=self.save_image
        ).pack(side="right", padx=10)

        ttk.Button(
            toolbar,
            text="Reset",
            command=self.reset_image
        ).pack(side="right", padx=10)

        # Brightness control

        control_frame = tk.Frame(
            self.root,
            bg="#161b22"
        )

        control_frame.pack(
            fill="x",
            padx=20
        )

        tk.Label(
            control_frame,
            text="Brightness Amount:",
            font=("Segoe UI", 11),
            bg="#161b22",
            fg="white"
        ).pack(side="left", padx=10)

        self.slider = tk.Scale(
            control_frame,
            from_=0,
            to=255,
            orient="horizontal",
            variable=self.amount,
            length=300,
            bg="#161b22",
            fg="white",
            highlightthickness=0,
            troughcolor="#30363d"
        )

        self.slider.pack(side="left")

        # Image information

        tk.Label(
            self.root,
            textvariable=self.image_info,
            font=("Segoe UI", 10),
            bg="#161b22",
            fg="#8b949e"
        ).pack(pady=5)

        # Image panels

        image_frame = tk.Frame(
            self.root,
            bg="#161b22"
        )

        image_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        image_frame.columnconfigure(0, weight=1)
        image_frame.columnconfigure(1, weight=1)
        image_frame.rowconfigure(0, weight=1)

        original_panel = tk.Frame(
            image_frame,
            bg="#0d1117"
        )

        original_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 5)
        )

        processed_panel = tk.Frame(
            image_frame,
            bg="#0d1117"
        )

        processed_panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(5, 0)
        )

        tk.Label(
            original_panel,
            text="ORIGINAL IMAGE",
            bg="#0d1117",
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=15)

        tk.Label(
            processed_panel,
            text="PROCESSED IMAGE",
            bg="#0d1117",
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=15)

        self.original_label = tk.Label(
            original_panel,
            text="No image selected",
            bg="#0d1117",
            fg="#8b949e"
        )

        self.original_label.pack(
            expand=True
        )

        self.processed_label = tk.Label(
            processed_panel,
            text="No filter applied",
            bg="#0d1117",
            fg="#8b949e"
        )

        self.processed_label.pack(
            expand=True
        )

        # Status bar

        self.status_label = tk.Label(
            self.root,
            textvariable=self.status,
            bg="#21262d",
            fg="#58a6ff",
            font=("Segoe UI", 11),
            anchor="w",
            padx=15,
            pady=12
        )

        self.status_label.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        self.update_controls()

    def update_controls(self, event=None):

        if self.operation.get() == "Negative Filter":
            self.slider.configure(state="disabled")
        else:
            self.slider.configure(state="normal")

    def open_image(self):

        filename = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                (
                    "Image files",
                    "*.jpg *.jpeg *.png *.bmp *.pgm"
                ),
                ("All files", "*.*")
            ]
        )

        if not filename:
            return

        try:
            with Image.open(filename) as image:
                self.original_image = (
                    ImageOps.exif_transpose(image).convert("L")
                )

            self.reset_image()

            self.show_image(
                self.original_image,
                self.original_label,
                original=True
            )

            width, height = self.original_image.size

            self.image_info.set(
                f"{Path(filename).name} | "
                f"{width} x {height} | "
                f"{width * height:,} pixels"
            )

            self.set_status(
                "Image loaded successfully.",
                "#3fb950"
            )

        except Exception as error:
            messagebox.showerror(
                "Image Error",
                str(error)
            )

    def show_image(self, image, label, original):

        preview = image.copy()

        preview.thumbnail(
            (430, 360),
            Image.Resampling.LANCZOS
        )

        photo = ImageTk.PhotoImage(preview)

        label.configure(
            image=photo,
            text=""
        )

        if original:
            self.original_preview = photo
        else:
            self.processed_preview = photo

    def apply_filter(self):

        if self.original_image is None:
            messagebox.showwarning(
                "Warning",
                "Please select an image first."
            )
            return

        if not EXECUTABLE.exists():
            messagebox.showerror(
                "Build Error",
                "Run build.bat before using the application."
            )
            return

        operations = {
            "Negative Filter": "negative",
            "Increase Brightness": "brighten",
            "Decrease Brightness": "darken"
        }

        operation = operations[self.operation.get()]

        self.reset_image()

        self.set_status(
            "Processing with C and SIMD Assembly...",
            "#58a6ff"
        )

        self.root.update_idletasks()

        try:
            with tempfile.TemporaryDirectory() as directory:

                input_path = Path(directory) / "input.pgm"
                output_path = Path(directory) / "output.pgm"

                self.original_image.save(input_path)

                command = [
                    str(EXECUTABLE),
                    str(input_path),
                    str(output_path),
                    operation
                ]

                if operation != "negative":
                    command.append(str(self.amount.get()))

                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    errors="replace",
                    creationflags=subprocess.CREATE_NO_WINDOW
                )

                if (
                    result.returncode != 0
                    or "Verification: PASSED" not in result.stdout
                ):
                    raise RuntimeError(
                        result.stdout
                        + "\n"
                        + result.stderr
                    )

                with Image.open(BytesIO(output_path.read_bytes())) as image:
                    self.processed_image = image.copy()

            self.show_image(
                self.processed_image,
                self.processed_label,
                original=False
            )

            self.set_status(
                "Verification: PASSED | "
                "C and Assembly results are identical.",
                "#3fb950"
            )

        except Exception as error:

            self.set_status(
                "Processing failed.",
                "#f85149"
            )

            messagebox.showerror(
                "Processing Error",
                str(error)
            )

    def save_image(self):

        if self.processed_image is None:
            messagebox.showwarning(
                "Warning",
                "Apply a filter first."
            )
            return

        filename = filedialog.asksaveasfilename(
            title="Save processed image",
            defaultextension=".png",
            filetypes=[
                ("PNG image", "*.png"),
                ("JPEG image", "*.jpg"),
                ("PGM image", "*.pgm")
            ]
        )

        if not filename:
            return

        try:
            self.processed_image.save(filename)

            self.set_status(
                "Image saved successfully.",
                "#3fb950"
            )

        except Exception as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )

    def reset_image(self):

        self.processed_image = None
        self.processed_preview = None

        self.processed_label.configure(
            image="",
            text="No filter applied"
        )

        self.set_status(
            "Ready.",
            "#58a6ff"
        )

    def set_status(self, message, color):

        self.status.set(message)
        self.status_label.configure(fg=color)


if __name__ == "__main__":

    root = tk.Tk()
    app = ImageProcessingApp(root)
    root.mainloop()