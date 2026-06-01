from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ParsedLineItem:
    line_number: int
    product_name: str
    hsn_code: str | None
    quantity: float | None
    unit: str | None
    unit_price: float
    total_price: float | None = None


@dataclass
class ParsedInvoice:
    file_path: str
    filename: str
    supplier_name: str | None = None
    invoice_number: str | None = None
    invoice_date: datetime | None = None
    currency: str = "USD"
    line_items: list[ParsedLineItem] = field(default_factory=list)
    parse_error: str | None = None
    extraction_method: str = "unknown"  # text | ocr | failed
