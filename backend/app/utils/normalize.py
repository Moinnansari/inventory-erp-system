"""
Product name normalization for deduplication, search, and OCR cleanup.
"""

from __future__ import annotations

import re
import unicodedata

# Common OCR misreads on Apex invoices
_OCR_TOKEN_FIXES: tuple[tuple[str, str], ...] = (
    (r"\bJAWT\b", "AWT"),
    (r"\bIWT\b", "AWT"),
    (r"\bAPEX\s*-\s*", "APEX "),
    (r"\bA\s*-\s*(\d)", r"A \1"),
    (r"\bLS\s+", ""),
    (r"\bIR\b", "LTR"),
)

# Strip marketing / accessory tails often glued by OCR
_DESCRIPTION_TAIL_RE = re.compile(
    r"\s+(?:COME|COMES)\s+WITH\b.*$",
    re.I,
)
_PAREN_ACCESSORY_RE = re.compile(
    r"\s*\([^)]*(?:ACCESSOR|HOSE|CABLE|NOZZLE|CONNECTOR)[^)]*\)\s*.*$",
    re.I,
)

_JUNK_CHARS_RE = re.compile(r"[\|\[\]«»{}\\`~^*+=<>@#]+")
_PUNCT_RUN_RE = re.compile(r"[^\w\s&./-]{2,}")
_MULTI_SPACE_RE = re.compile(r"\s+")


def clean_ocr_product_name(name: str) -> str:
    """Remove OCR garbage and long accessory descriptions before normalization."""
    if not name:
        return ""

    value = unicodedata.normalize("NFKC", name).strip()
    value = _JUNK_CHARS_RE.sub(" ", value)
    value = value.replace("—", "-").replace("–", "-")

    for pattern, repl in _OCR_TOKEN_FIXES:
        value = re.sub(pattern, repl, value, flags=re.I)

    value = _DESCRIPTION_TAIL_RE.sub("", value)
    value = _PAREN_ACCESSORY_RE.sub("", value)

    # Drop leading line-no artifacts: « 2 «, | 3 |
    value = re.sub(r"^[\d\s\|«».\-+]+", "", value).strip()

    return _MULTI_SPACE_RE.sub(" ", value).strip()


def normalize_product_name(name: str) -> str:
    """
    Canonical product key for deduplication and lookup.

    Rules:
    - Uppercase
    - Trim / collapse whitespace
    - Hyphens & underscores → spaces
    - Remove OCR junk and duplicate punctuation
    - Apply OCR token corrections
    """
    value = clean_ocr_product_name(name)
    if not value:
        return ""

    value = value.upper()
    value = value.replace("-", " ").replace("_", " ")
    value = value.replace(".", " ")
    value = _JUNK_CHARS_RE.sub(" ", value)
    value = _PUNCT_RUN_RE.sub(" ", value)

    for pattern, repl in _OCR_TOKEN_FIXES:
        value = re.sub(pattern, repl, value, flags=re.I)

    value = _MULTI_SPACE_RE.sub(" ", value).strip()

    # Normalize ampersand spacing
    value = re.sub(r"\s*&\s*", " & ", value)
    value = _MULTI_SPACE_RE.sub(" ", value).strip()

    return value


def display_product_name(name: str) -> str:
    """Human-friendly title case display name (storage uses normalized for matching)."""
    normalized = normalize_product_name(name)
    if not normalized:
        return name.strip()
    # Keep codes like B201, MOTC uppercase
    return normalized


def normalize_hsn(hsn: str | None) -> str | None:
    if not hsn:
        return None
    cleaned = re.sub(r"\D", "", hsn.strip())
    return cleaned if len(cleaned) == 8 else None


def parse_money(value: str | float | int | None) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()
    if not text or text.upper() in {"NA", "N/A", "-"}:
        return None

    text = text.replace("$", "").replace(",", "").replace(" ", "")
    try:
        return float(text)
    except ValueError:
        match = re.search(r"[\d.]+", text)
        return float(match.group()) if match else None
