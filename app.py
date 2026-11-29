
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk, ImageOps
from io import BytesIO
import subprocess
import tempfile
import threading
import queue
import re


ROOT = Path(__file__).resolve().parent
EXECUTABLE = ROOT / "build" / "image_processing.exe"
BENCHMARK = ROOT / "build" / "benchmark.exe"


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

        self.benchmark_running = False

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
            padding=10,
            background="#30363d",
            foreground="white",
            borderwidth=0
        )

        style.map(
            "TButton",
            background=[
                ("disabled", "#21262d"),
                ("pressed", "#484f58"),
                ("active", "#484f58")
            ],
            foreground=[
                ("disabled", "#8b949e")
            ]
        )

        style.configure(
            "Accent.TButton",
            background="#238636",
            foreground="white"
        )

        style.map(
            "Accent.TButton",
            background=[
                ("disabled", "#21262d"),
                ("pressed", "#196c2e"),
                ("active", "#2ea043")
            ]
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

        self.apply_button = ttk.Button(
            toolbar,
            text="Apply Filter",
            style="Accent.TButton",
            command=self.apply_filter
        )

        self.apply_button.pack(
            side="left",
            padx=10
        )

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

        # Brightness and benchmark controls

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

        self.benchmark_button = ttk.Button(
            control_frame,
            text="Run Benchmark",
            command=self.run_benchmark
        )

        self.benchmark_button.pack(
            side="right",
            padx=10
        )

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
            text="ORIGINAL IMAGE (GRAYSCALE)",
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

        if self.benchmark_running:
            return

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

        if self.benchmark_running:
            return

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
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=120
                )

                if (
                    result.returncode != 0
                    or "Verification: PASSED" not in result.stdout
                ):

                    raise RuntimeError(
                        result.stdout + "\n" + result.stderr
                    )

                # Read into memory to prevent Windows file locking

                with Image.open(
                    BytesIO(output_path.read_bytes())
                ) as image:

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

    def run_benchmark(self):

        if self.benchmark_running:
            return

        if not BENCHMARK.exists():

            messagebox.showerror(
                "Build Error",
                "Run build.bat first."
            )

            return

        self.benchmark_running = True

        self.benchmark_button.configure(
            state="disabled",
            text="Running Benchmark..."
        )

        self.apply_button.configure(
            state="disabled"
        )

        self.set_status(
            "Running C and Assembly performance benchmark...",
            "#58a6ff"
        )

        result_queue = queue.Queue()

        def worker():

            try:

                result = subprocess.run(
                    [str(BENCHMARK)],
                    capture_output=True,
                    text=True,
                    errors="replace",
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=120
                )

                if result.returncode != 0:

                    raise RuntimeError(
                        result.stdout + "\n" + result.stderr
                    )

                result_queue.put(
                    (True, result.stdout)
                )

            except Exception as error:

                result_queue.put(
                    (False, str(error))
                )

        def check_result():

            try:

                success, output = result_queue.get_nowait()

            except queue.Empty:

                self.root.after(100, check_result)

                return

            self.benchmark_running = False

            self.benchmark_button.configure(
                state="normal",
                text="Run Benchmark"
            )

            self.apply_button.configure(
                state="normal"
            )

            if success:

                self.show_benchmark_results(output)

            else:

                self.set_status(
                    "Benchmark failed.",
                    "#f85149"
                )

                messagebox.showerror(
                    "Benchmark Error",
                    output
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

        self.root.after(
            100,
            check_result
        )

    def show_benchmark_results(self, output):

        pattern = (
            r"Filter:\s*([^\r\n]+)\s+"
            r"C average time:\s*([\d.]+)\s*ms\s+"
            r"Assembly average time:\s*([\d.]+)\s*ms\s+"
            r"Speedup \(C/ASM\):\s*([\d.]+)x\s+"
            r"Verification:\s*PASSED"
        )

        matches = re.findall(pattern, output)

        if len(matches) != 3:

            self.set_status(
                "Could not read benchmark results.",
                "#f85149"
            )

            messagebox.showerror(
                "Benchmark Error",
                output
            )

            return

        results = [
            (
                name.strip(),
                float(c),
                float(asm),
                float(speedup)
            )
            for name, c, asm, speedup in matches
        ]

        self.set_status(
            "Benchmark completed successfully.",
            "#3fb950"
        )

        window = tk.Toplevel(self.root)

        window.title("Performance Benchmark")
        window.geometry("820x700")
        window.minsize(820, 700)
        window.configure(bg="#161b22")

        # Benchmark header

        tk.Label(
            window,
            text="PERFORMANCE BENCHMARK",
            font=("Segoe UI", 22, "bold"),
            bg="#161b22",
            fg="white"
        ).pack(pady=(25, 5))

        tk.Label(
            window,
            text="4096 x 4096 pixels | 100 iterations",
            font=("Segoe UI", 11),
            bg="#161b22",
            fg="#8b949e"
        ).pack()

        tk.Label(
            window,
            text="GCC -O2 / SSE2 Assembly",
            font=("Segoe UI", 11),
            bg="#161b22",
            fg="#8b949e"
        ).pack(pady=(0, 10))

        tk.Label(
            window,
            text="Lower execution time is better",
            font=("Segoe UI", 10),
            bg="#161b22",
            fg="#8b949e"
        ).pack()

        # Performance chart

        canvas = tk.Canvas(
            window,
            width=760,
            height=420,
            bg="#0d1117",
            highlightthickness=0
        )

        canvas.pack(
            padx=20,
            pady=15
        )

        max_time = max(
            max(c, asm)
            for _, c, asm, _ in results
        )

        max_time = max(max_time, 0.000001)

        for index, result in enumerate(results):

            name, c_time, asm_time, speedup = result

            y = 20 + index * 135

            speed_color = (
                "#3fb950"
                if speedup >= 1.0
                else "#f0883e"
            )

            canvas.create_text(
                25,
                y,
                text=name,
                anchor="w",
                fill="white",
                font=("Segoe UI", 12, "bold")
            )

            canvas.create_text(
                730,
                y,
                text=f"Speedup: {speedup:.2f}x",
                anchor="e",
                fill=speed_color,
                font=("Segoe UI", 12, "bold")
            )

            bars = [
                ("C", c_time, "#58a6ff"),
                ("Assembly", asm_time, "#3fb950")
            ]

            for row, (label, value, color) in enumerate(bars):

                bar_y = y + 25 + row * 38

                bar_width = (
                    value / max_time
                ) * 450

                canvas.create_text(
                    25,
                    bar_y + 12,
                    text=label,
                    anchor="w",
                    fill="#e6edf3",
                    font=("Segoe UI", 10)
                )

                canvas.create_rectangle(
                    125,
                    bar_y,
                    125 + bar_width,
                    bar_y + 25,
                    fill=color,
                    outline=""
                )

                canvas.create_text(
                    595,
                    bar_y + 12,
                    text=f"{value:.4f} ms",
                    anchor="w",
                    fill="white",
                    font=("Segoe UI", 10)
                )

            if index < len(results) - 1:

                canvas.create_line(
                    20,
                    y + 108,
                    740,
                    y + 108,
                    fill="#30363d"
                )

        tk.Label(
            window,
            text="Verification: PASSED | All results are identical.",
            font=("Segoe UI", 11, "bold"),
            bg="#161b22",
            fg="#3fb950"
        ).pack(pady=5)

        # Benchmark buttons

        button_frame = tk.Frame(
            window,
            bg="#161b22"
        )

        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text="Save Results",
            command=lambda: self.save_benchmark_results(output)
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="Close",
            command=window.destroy
        ).pack(side="left", padx=10)

    def save_benchmark_results(self, output):

        filename = filedialog.asksaveasfilename(
            title="Save benchmark results",
            defaultextension=".txt",
            initialfile="benchmark.txt",
            filetypes=[
                ("Text file", "*.txt")
            ]
        )

        if not filename:
            return

        try:

            Path(filename).write_text(
                output,
                encoding="utf-8"
            )

            messagebox.showinfo(
                "Success",
                "Benchmark results saved successfully."
            )

        except Exception as error:

            messagebox.showerror(
                "Save Error",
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
