import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
import numpy as np
from PIL import Image, ImageTk


SUPPORTED_FORMATS = [("Image Files", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff")]
PREVIEW_SIZE = (420, 280)


class ImageProcessingApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Digital Image Processing GUI")
        self.root.geometry("980x760")
        self.root.minsize(900, 680)

        self.original_bgr = None
        self.current_path = None
        self.photo_refs = {}
        self.last_results = {}

        self._build_ui()

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        controls = tk.Frame(self.root, padx=10, pady=10)
        controls.grid(row=0, column=0, sticky="ew")
        controls.columnconfigure(0, weight=0)
        controls.columnconfigure(1, weight=0)
        controls.columnconfigure(2, weight=1)

        tk.Button(controls, text="Load Image", command=self.load_image, width=16).grid(
            row=0, column=0, padx=(0, 8)
        )
        tk.Button(
            controls, text="Save Results", command=self.save_results, width=16
        ).grid(row=0, column=1, padx=(0, 8))

        self.status_var = tk.StringVar(value="Select an image to begin.")
        tk.Label(controls, textvariable=self.status_var, anchor="w").grid(
            row=0, column=2, sticky="ew"
        )

        grid_frame = tk.Frame(self.root, padx=10, pady=10)
        grid_frame.grid(row=1, column=0, sticky="nsew")
        for row in range(2):
            grid_frame.rowconfigure(row, weight=1)
        for col in range(2):
            grid_frame.columnconfigure(col, weight=1)

        self.preview_labels = {}
        tiles = [
            ("Spatial Smoothing", 0, 0),
            ("Spatial Sharpening", 0, 1),
            ("Frequency Smoothing", 1, 0),
            ("Frequency Sharpening", 1, 1),
        ]

        for title, row, col in tiles:
            tile = tk.LabelFrame(grid_frame, text=title, padx=8, pady=8)
            tile.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            tile.rowconfigure(0, weight=1)
            tile.columnconfigure(0, weight=1)
            preview = tk.Label(tile, text="No image loaded", bd=1, relief="solid")
            preview.grid(row=0, column=0, sticky="nsew")
            self.preview_labels[title] = preview

    def load_image(self) -> None:
        file_path = filedialog.askopenfilename(filetypes=SUPPORTED_FORMATS)
        if not file_path:
            self.status_var.set("Load cancelled.")
            return

        image = cv2.imread(file_path, cv2.IMREAD_COLOR)
        if image is None:
            messagebox.showerror("Invalid Image", "Unable to open selected file.")
            self.status_var.set("Error: Could not read selected image.")
            return

        self.original_bgr = image
        self.current_path = file_path
        self.status_var.set("Image loaded. Processing...")
        self.process_and_display()

    def process_and_display(self) -> None:
        if self.original_bgr is None:
            return

        bgr = self.original_bgr
        try:
            spatial_smooth = self.spatial_smoothing(bgr)
            spatial_sharp = self.spatial_sharpening(bgr)
            freq_smooth = self.frequency_smoothing(bgr)
            freq_sharp = self.frequency_sharpening(bgr)
        except Exception as exc:
            messagebox.showerror("Processing Error", str(exc))
            self.status_var.set(f"Error: {exc}")
            return

        self.last_results = {
            "Spatial Smoothing": spatial_smooth,
            "Spatial Sharpening": spatial_sharp,
            "Frequency Smoothing": freq_smooth,
            "Frequency Sharpening": freq_sharp,
        }

        for title, array_bgr in self.last_results.items():
            self._update_preview(title, array_bgr)

        self.status_var.set("Processing complete.")

    @staticmethod
    def spatial_smoothing(bgr_image: np.ndarray) -> np.ndarray:
        return cv2.GaussianBlur(bgr_image, (7, 7), 0)

    @staticmethod
    def spatial_sharpening(bgr_image: np.ndarray) -> np.ndarray:
        blurred = cv2.GaussianBlur(bgr_image, (0, 0), 2.0)
        sharpened = cv2.addWeighted(bgr_image, 1.7, blurred, -0.7, 0)
        return np.clip(sharpened, 0, 255).astype(np.uint8)

    def frequency_smoothing(self, bgr_image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
        rows, cols = gray.shape
        crow, ccol = rows // 2, cols // 2

        spectrum = np.fft.fftshift(np.fft.fft2(gray))
        y, x = np.ogrid[:rows, :cols]
        radius = max(10, int(min(rows, cols) * 0.12))
        low_pass = ((x - ccol) ** 2 + (y - crow) ** 2) <= radius**2

        filtered = spectrum * low_pass
        inverse = np.fft.ifft2(np.fft.ifftshift(filtered))
        magnitude = np.abs(inverse)
        normalized = cv2.normalize(magnitude, None, 0, 255, cv2.NORM_MINMAX)
        gray_u8 = normalized.astype(np.uint8)
        return cv2.cvtColor(gray_u8, cv2.COLOR_GRAY2BGR)

    def frequency_sharpening(self, bgr_image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
        rows, cols = gray.shape
        crow, ccol = rows // 2, cols // 2

        spectrum = np.fft.fftshift(np.fft.fft2(gray))
        y, x = np.ogrid[:rows, :cols]
        radius = max(8, int(min(rows, cols) * 0.08))
        low_pass = ((x - ccol) ** 2 + (y - crow) ** 2) <= radius**2
        high_pass = 1 - low_pass.astype(np.uint8)

        filtered = spectrum * high_pass
        inverse = np.fft.ifft2(np.fft.ifftshift(filtered))
        magnitude = np.abs(inverse)
        normalized = cv2.normalize(magnitude, None, 0, 255, cv2.NORM_MINMAX)
        gray_u8 = normalized.astype(np.uint8)
        return cv2.cvtColor(gray_u8, cv2.COLOR_GRAY2BGR)

    def _update_preview(self, title: str, bgr_image: np.ndarray) -> None:
        preview = self.preview_labels[title]
        rgb = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb)
        pil_image.thumbnail(PREVIEW_SIZE, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(pil_image)
        preview.config(image=photo, text="")
        self.photo_refs[title] = photo

    def save_results(self) -> None:
        if not self.last_results:
            messagebox.showinfo("No Results", "Load and process an image first.")
            return

        output_dir = filedialog.askdirectory(title="Select folder to save results")
        if not output_dir:
            self.status_var.set("Save cancelled.")
            return

        for title, img in self.last_results.items():
            file_name = f"{title.lower().replace(' ', '_')}.png"
            cv2.imwrite(f"{output_dir}/{file_name}", img)
        self.status_var.set("Results saved successfully.")


def main() -> None:
    root = tk.Tk()
    app = ImageProcessingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
