from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path

import pdfplumber

from app.parsers.text_line_parser import parse_line_items_from_text
from app.parsers.types import ParsedInvoice, ParsedLineItem
from app.services.ocr_service import OcrService
from app.utils.normalize import parse_money
from app.utils.ocr_postprocess import clean_ocr_text_block, clean_parsed_product_name
from app.utils.pdf_text_detect import extract_text_with_pdfplumber, pdf_has_extractable_text

logger = logging.getLogger(__name__)

DATE_RE = re.compile(r"Date:\s*(\d{2}/\d{2}/\d{4})", re.I)
INV_RE = re.compile(r"INV:\s*([\w-]+)", re.I)
SUPPLIER_RE = re.compile(r"(APEX\s+CHEMICALS[^\n]*)", re.I)

__all__ = ["ParsedInvoice", "ParsedLineItem", "parse_invoice_pdf"]


def _parse_date(text: str) -> datetime | None:
    match = DATE_RE.search(text)
    if not match:
        return None
    try:
        return datetime.strptime(match.group(1), "%d/%m/%Y")
    except ValueError:
        return None


def _parse_header(text: str) -> tuple[str | None, str | None, datetime | None]:
    supplier = None
    sm = SUPPLIER_RE.search(text)
    if sm:
        supplier = sm.group(1).strip().split("\n")[0][:256]

    inv_num = INV_RE.search(text)
    invoice_number = inv_num.group(1).strip() if inv_num else None
    invoice_date = _parse_date(text)
    return supplier, invoice_number, invoice_date


def _header_indexes(header: list[str | None]) -> dict[str, int]:
    joined = [((c or "").replace("\n", " ").strip().upper()) for c in header]
    mapping: dict[str, int] = {}

    def find(*needles: str) -> int | None:
        for i, cell in enumerate(joined):
            if all(n in cell for n in needles):
                return i
        return None

    desc = find("PRODUCT", "DESCRIPTION") or find("DESCRIPTION")
    if desc is not None:
        mapping["description"] = desc

    for i, cell in enumerate(joined):
        if "HS" in cell and "CODE" in cell:
            mapping["hsn"] = i
            break

    for i, cell in enumerate(joined):
        if cell == "QTY" or cell.startswith("QTY"):
            mapping["qty"] = i
            break

    for i, cell in enumerate(joined):
        if "UNIT" in cell and "PRICE" in cell:
            mapping["unit_price"] = i
            break
        if cell.startswith("UNIT") and i + 1 < len(joined) and "PRICE" in joined[i + 1]:
            mapping["unit_price"] = i
            break

    for i, cell in enumerate(joined):
        if "TOTAL" in cell and "USD" in cell:
            mapping["total"] = i
            break

    return mapping


def _row_from_table(row: list, cols: dict[str, int]) -> ParsedLineItem | None:
    if not row or len(row) < 4:
        return None

    line_no_raw = (row[0] or "").strip()
    if not line_no_raw.isdigit():
        return None

    desc_idx = cols.get("description", 1)
    hsn_idx = cols.get("hsn", 2)
    qty_idx = cols.get("qty", 5)
    price_idx = cols.get("unit_price", len(row) - 2)
    total_idx = cols.get("total", len(row) - 1)

    product_name = clean_parsed_product_name((row[desc_idx] or "").strip())
    if not product_name or product_name.upper().startswith("TOTAL"):
        return None

    hsn = (row[hsn_idx] or "").strip() if hsn_idx < len(row) else None
    hsn_code = re.sub(r"\D", "", hsn) if hsn and hsn.upper() != "NA" else None

    qty_cell = row[qty_idx] if qty_idx < len(row) else None
    unit_cell = row[qty_idx + 1] if qty_idx + 1 < len(row) else None
    quantity = parse_money(qty_cell)
    unit = (unit_cell or "").strip() or None

    unit_price = parse_money(row[price_idx] if price_idx < len(row) else None)
    total_price = parse_money(row[total_idx] if total_idx < len(row) else None)

    if unit_price is None:
        return None

    return ParsedLineItem(
        line_number=int(line_no_raw),
        product_name=product_name,
        hsn_code=hsn_code,
        quantity=quantity,
        unit=unit,
        unit_price=unit_price,
        total_price=total_price,
    )


def _parse_from_tables(pdf_path: Path) -> tuple[str, list[ParsedLineItem]]:
    full_text_parts: list[str] = []
    line_items: list[ParsedLineItem] = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            full_text_parts.append(text)
            for table in page.extract_tables() or []:
                if not table or len(table) < 2:
                    continue
                header = table[0]
                header_text = " ".join((c or "") for c in header).upper()
                if "PRODUCT" not in header_text or "HS" not in header_text:
                    continue

                cols = _header_indexes(header)
                if "description" not in cols:
                    continue

                for row in table[1:]:
                    parsed = _row_from_table(row, cols)
                    if parsed:
                        line_items.append(parsed)

    return "\n".join(full_text_parts), line_items


def _finalize_invoice(
    result: ParsedInvoice,
    full_text: str,
    line_items: list[ParsedLineItem],
    *,
    ocr_mode: bool,
) -> ParsedInvoice:
    supplier, inv_no, inv_date = _parse_header(full_text)
    result.supplier_name = supplier
    result.invoice_number = inv_no
    result.invoice_date = inv_date

    if not line_items:
        line_items = parse_line_items_from_text(full_text, ocr_mode=ocr_mode)

    result.line_items = line_items

    if not line_items:
        if not full_text.strip():
            result.parse_error = "No extractable content from PDF."
        else:
            result.parse_error = "Could not detect product line items in invoice text."

    return result


def parse_invoice_pdf(pdf_path: Path) -> ParsedInvoice:
    result = ParsedInvoice(
        file_path=str(pdf_path.resolve()),
        filename=pdf_path.name,
    )

    try:
        has_text = pdf_has_extractable_text(pdf_path)

        if has_text:
            full_text, line_items = _parse_from_tables(pdf_path)
            if not line_items:
                full_text = extract_text_with_pdfplumber(pdf_path)
                line_items = parse_line_items_from_text(full_text, ocr_mode=False)

            result.extraction_method = "text"
            return _finalize_invoice(result, full_text, line_items, ocr_mode=False)

        # Scanned / image PDF → OCR fallback
        logger.info("No extractable text in %s — using OCR", pdf_path.name)
        ocr = OcrService()
        try:
            full_text = clean_ocr_text_block(ocr.extract_text_from_pdf(pdf_path))
        except RuntimeError as exc:
            result.extraction_method = "failed"
            result.parse_error = str(exc)
            return result

        line_items = parse_line_items_from_text(full_text, ocr_mode=True)
        result.extraction_method = "ocr"
        return _finalize_invoice(result, full_text, line_items, ocr_mode=True)

    except Exception as exc:
        logger.exception("Failed parsing %s", pdf_path)
        result.extraction_method = "failed"
        result.parse_error = str(exc)

    return result
