"""OCR extraction for scanned / image-based invoice PDFs."""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path
from pdf2image.exceptions import PDFInfoNotInstalledError

from app.core.config import get_settings
from app.utils.image_preprocess import preprocess_for_ocr

logger = logging.getLogger(__name__)

TESSERACT_CONFIG = r"--oem 3 --psm 6"


class OcrService:
    def __init__(self) -> None:
        settings = get_settings()
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
        self.poppler_path = settings.poppler_path
        self.dpi = settings.ocr_dpi

    def is_available(self) -> bool:
        return shutil.which("tesseract") is not None or bool(get_settings().tesseract_cmd)

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        if not self.is_available():
            raise RuntimeError(
                "Tesseract is not installed. Run: brew install tesseract"
            )

        try:
            images = convert_from_path(
                str(pdf_path),
                dpi=self.dpi,
                poppler_path=self.poppler_path,
            )
        except PDFInfoNotInstalledError as exc:
            raise RuntimeError(
                "Poppler is not installed or not on PATH. Run: brew install poppler"
            ) from exc

        if not images:
            return ""

        pages: list[str] = []
        for index, image in enumerate(images):
            processed = preprocess_for_ocr(image)
            text = pytesseract.image_to_string(processed, config=TESSERACT_CONFIG)
            pages.append(text)
            logger.debug("OCR page %s: %s chars", index + 1, len(text))

        return "\n".join(pages)
