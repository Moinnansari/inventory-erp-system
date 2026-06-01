"""OpenCV preprocessing to improve OCR accuracy on scanned invoices."""

import numpy as np
from PIL import Image


def preprocess_for_ocr(pil_image: Image.Image) -> Image.Image:
    """
    Grayscale → denoise → adaptive threshold → sharpen.
    Returns a PIL image suitable for pytesseract.
    """
    import cv2

    rgb = pil_image.convert("RGB")
    arr = np.array(rgb)
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)

    # Denoise while preserving edges
    denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)

    # Adaptive threshold handles uneven lighting on scans
    thresh = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )

    # Mild sharpen
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    sharpened = cv2.filter2D(thresh, -1, kernel)

    return Image.fromarray(sharpened)
