"""Detect whether a PDF has machine-readable text vs scanned images."""

from pathlib import Path

import pdfplumber

# Minimum characters across all pages to treat PDF as text-based
MIN_TEXT_CHARS = 40


def pdf_has_extractable_text(pdf_path: Path, min_chars: int = MIN_TEXT_CHARS) -> bool:
    with pdfplumber.open(pdf_path) as pdf:
        total = 0
        for page in pdf.pages:
            total += len((page.extract_text() or "").strip())
            if total >= min_chars:
                return True
    return False


def extract_text_with_pdfplumber(pdf_path: Path) -> str:
    parts: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            parts.append(page.extract_text() or "")
    return "\n".join(parts)
