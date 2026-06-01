"""Parse product line items from invoice plain text (pdfplumber or OCR)."""

from __future__ import annotations

import re

from app.parsers.types import ParsedLineItem
from app.utils.normalize import parse_money
from app.utils.ocr_postprocess import clean_parsed_product_name

# Standard commercial invoice row
LINE_RE = re.compile(
    r"^(\d+)\s+(.+?)\s+(\d{8})\s+.+?\s+([\d,]+)\s+(LTR|KG|SET|PCS|MT|EA)\b"
    r".+?\$\s*([\d,.\s]+)\s+\$\s*([\d,.\s]+)",
    re.I,
)

# OCR-tolerant: optional $ signs, flexible spacing
LINE_RE_OCR = re.compile(
    r"^(\d{1,3})\s+(.{3,}?)\s+(\d{8})\s+"
    r"(?:.+?\s+)?([\d,]+)\s+(LTR|KG|SET|PCS|MT|EA)\b"
    r".*?([\d,]+(?:\.\d{2})?)\s*$",
    re.I,
)

# Fallback: find HSN + prices anywhere on line starting with line number
HSN_LINE_RE = re.compile(
    r"^(\d{1,3})\s+(.+?)\s+(\d{8})\b(.*)$",
    re.I,
)


def _is_valid_hsn(hsn: str) -> bool:
    if not hsn or len(hsn) != 8 or not hsn.isdigit():
        return False
    chapter = int(hsn[:2])
    # Tariff chapters used on Apex chemical invoices
    return chapter in {28, 29, 34, 38, 39, 48, 84} or (30 <= chapter <= 42)


def _parse_prices_from_tail(tail: str) -> tuple[float | None, float | None]:
    # Prefer dollar amounts
    dollar = re.findall(r"\$\s*([\d,]+(?:\.\d{2})?)", tail)
    values: list[float] = []
    for m in dollar:
        v = parse_money(m)
        if v is not None and 0 < v < 10_000:
            values.append(v)

    if not values:
        money = re.findall(r"[\d,]+\.\d{2}", tail)
        for m in money:
            v = parse_money(m)
            if v is not None and 0 < v < 10_000:
                values.append(v)

    if not values:
        return None, None
    if len(values) == 1:
        return values[0], None
    unit, total = min(values), max(values)
    # When OCR merges unit + total, the larger value is often line total
    if total and unit and total / unit > 50:
        return unit, total
    return unit, total


def _parse_ocr_heuristic_line(line: str) -> ParsedLineItem | None:
    """Extract a product row when table structure is broken (CIPL-style OCR)."""
    upper = line.upper()
    if any(x in upper for x in ("TEL:", "FAX:", "E-MAIL", "SINGAPORE 6", "PHONE", "@")):
        return None

    hsn_match = re.search(r"\b(\d{8})\b", line)
    if not hsn_match:
        return None

    hsn_code = hsn_match.group(1)
    if not _is_valid_hsn(hsn_code):
        return None
    before = line[: hsn_match.start()]
    after = line[hsn_match.end() :]

    # Skip header / non-product lines
    upper = line.upper()
    if "PRODUCT DESCRIPTION" in upper or "HS CODE" in upper or "GROSS WEIGHT" in upper:
        return None

    line_no = 0
    ln_match = re.match(r"^[\|\s\[\+\-]*(\d{1,3})[\s\|\]]+", before)
    if ln_match:
        line_no = int(ln_match.group(1))
        before = before[ln_match.end() :]

    product_name = re.sub(r"[\|\[\]\+\-]+", " ", before).strip()
    product_name = re.sub(r"\s+", " ", product_name)
    if len(product_name) < 3:
        return None
    if product_name.upper().startswith("TOTAL"):
        return None

    qty_match = re.search(
        r"([\d,]+)\s*(LTR|KG|SET|PCS|MT|EA|IR|BTL)\b", after, re.I
    )
    quantity = parse_money(qty_match.group(1)) if qty_match else None
    unit = qty_match.group(2).upper() if qty_match else None
    if unit == "IR":
        unit = "LTR"

    unit_price, total_price = _parse_prices_from_tail(after)
    if unit_price is None:
        # Sometimes only one price visible
        nums = re.findall(r"\d[\d,]*\.?\d*", after.replace("|", " "))
        floats = [parse_money(n) for n in nums]
        floats = [f for f in floats if f is not None and f > 0]
        if floats:
            unit_price = floats[0] if len(floats) == 1 else min(floats)
            total_price = max(floats) if len(floats) > 1 else None

    if unit_price is None or unit_price > 5000:
        return None

    return ParsedLineItem(
        line_number=line_no,
        product_name=clean_parsed_product_name(product_name),
        hsn_code=hsn_code,
        quantity=quantity,
        unit=unit,
        unit_price=unit_price,
        total_price=total_price,
    )


def parse_line_items_from_text(text: str, *, ocr_mode: bool = False) -> list[ParsedLineItem]:
    items: list[ParsedLineItem] = []
    seen: set[tuple[str, str]] = set()

    if ocr_mode:
        # OCR PDFs often contain invoice + packing list; keep invoice section only
        cap = text.upper()
        if "PACKING LIST" in cap:
            text = text[: cap.index("PACKING LIST")]

        for raw_line in text.splitlines():
            line = " ".join(raw_line.split())
            if not line:
                continue
            parsed = _parse_ocr_heuristic_line(line)
            if parsed:
                key = (parsed.product_name.upper(), parsed.hsn_code or "")
                if key not in seen:
                    seen.add(key)
                    items.append(parsed)
        if items:
            return sorted(items, key=lambda x: (x.line_number or 999, x.product_name))

    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        if not line or line.upper().startswith("TOTAL"):
            continue

        parsed: ParsedLineItem | None = None

        m = LINE_RE.match(line)
        if m:
            unit_price = parse_money(m.group(6))
            if unit_price is not None:
                parsed = ParsedLineItem(
                    line_number=int(m.group(1)),
                    product_name=clean_parsed_product_name(m.group(2).strip()),
                    hsn_code=m.group(3),
                    quantity=parse_money(m.group(4)),
                    unit=m.group(5).upper(),
                    unit_price=unit_price,
                    total_price=parse_money(m.group(7)) if m.lastindex and m.lastindex >= 7 else None,
                )

        if not parsed and ocr_mode:
            m2 = LINE_RE_OCR.match(line)
            if m2:
                unit_price = parse_money(m2.group(6))
                if unit_price is not None:
                    parsed = ParsedLineItem(
                        line_number=int(m2.group(1)),
                        product_name=clean_parsed_product_name(m2.group(2).strip()),
                        hsn_code=m2.group(3),
                        quantity=parse_money(m2.group(4)),
                        unit=m2.group(5).upper(),
                        unit_price=unit_price,
                    )

        if not parsed and ocr_mode:
            m3 = HSN_LINE_RE.match(line)
            if m3:
                unit_price, total_price = _parse_prices_from_tail(m3.group(4))
                if unit_price is not None:
                    qty_match = re.search(
                        r"([\d,]+)\s+(LTR|KG|SET|PCS|MT|EA)\b", m3.group(4), re.I
                    )
                    parsed = ParsedLineItem(
                        line_number=int(m3.group(1)),
                        product_name=clean_parsed_product_name(m3.group(2).strip()),
                        hsn_code=m3.group(3),
                        quantity=parse_money(qty_match.group(1)) if qty_match else None,
                        unit=qty_match.group(2).upper() if qty_match else None,
                        unit_price=unit_price,
                        total_price=total_price,
                    )

        if parsed:
            key = (parsed.product_name.upper(), parsed.hsn_code or "")
            if key not in seen:
                seen.add(key)
                items.append(parsed)

    return items
