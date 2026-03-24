# Digital Image Processing GUI

This project is a Python desktop application that allows a user to load an image and view four image-processing effects in a clean graphical interface.

The app demonstrates:
- Smoothing in spatial domain
- Sharpening in spatial domain
- Smoothing in frequency domain
- Sharpening in frequency domain

## What this project does

After you select an image, the app processes it and shows all four results in a 2x2 grid:

- **Spatial Smoothing**: uses Gaussian blur to reduce noise and fine details.
- **Spatial Sharpening**: uses an unsharp-style method to increase edge clarity.
- **Frequency Smoothing**: uses FFT low-pass filtering to preserve low frequencies and suppress high-frequency detail/noise.
- **Frequency Sharpening**: uses FFT high-pass filtering to emphasize high-frequency components (edges/textures).

## How it should work

1. Open the app.
2. Click **Load Image** and choose an image file (`.jpg`, `.jpeg`, `.png`, `.bmp`, `.tif`, `.tiff`).
3. The app automatically applies all four effects.
4. The processed outputs are displayed in the 2x2 preview area.
5. Optionally click **Save Results** to export all four outputs as PNG files.

## Project files

- `app.py` - main Tkinter GUI and image-processing logic.
- `requirements.txt` - Python dependencies needed to run the app.

## Requirements

- Python 3.9+ recommended
- Packages:
  - `opencv-python`
  - `numpy`
  - `Pillow`

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

## Notes

- If an invalid file is selected, the app shows an error message.
- Frequency-domain outputs are normalized for display intensity.
- Results are shown as processed previews and can be saved to a chosen folder.
