"""OCR text post-processing: merge multiline rows and clean noise."""

from __future__ import annotations

import re

from app.utils.normalize import clean_ocr_product_name

_LINE_START_RE = re.compile(r"^[\|\s\[\]«»+\-]*(\d{1,3})[\s\|]", re.I)
_HSN_RE = re.compile(r"\b\d{8}\b")


def merge_multiline_ocr_rows(text: str) -> str:
    """
    Merge broken OCR lines into single product rows.
    Continuation lines (no line number / HSN at start) append to previous buffer.
    """
    merged: list[str] = []
    buffer = ""

    for raw in text.splitlines():
        line = " ".join(raw.split())
        if not line:
            continue

        upper = line.upper()
        if upper.startswith("TOTAL") or "PACKING LIST" in upper:
            if buffer:
                merged.append(buffer)
                buffer = ""
            merged.append(line)
            continue

        is_new_row = bool(_LINE_START_RE.match(line)) or (
            _HSN_RE.search(line) and not buffer
        )

        if is_new_row:
            if buffer:
                merged.append(buffer)
            buffer = line
        elif buffer:
            buffer = f"{buffer} {line}"
        else:
            merged.append(line)

    if buffer:
        merged.append(buffer)

    return "\n".join(merged)


def clean_ocr_text_block(text: str) -> str:
    """Full OCR text cleanup before line-item parsing."""
    text = text.replace("\x0c", "\n")
    text = merge_multiline_ocr_rows(text)

    cleaned_lines: list[str] = []
    for line in text.splitlines():
        line = " ".join(line.split())
        if not line:
            continue
        # Skip obvious non-product OCR noise
        if re.match(r"^[\|\s\-\.]+$", line):
            continue
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def clean_parsed_product_name(name: str) -> str:
    """Final product name cleanup after extraction."""
    return clean_ocr_product_name(name)
