from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InvoiceListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    file_path: str
    shipment_folder: str | None
    supplier_name: str | None
    invoice_number: str | None
    invoice_date: datetime | None
    status: str
    line_count: int
    error_message: str | None
    ingested_at: datetime


class InvoiceListResponse(BaseModel):
    count: int
    results: list[InvoiceListItem]


class IngestionResponse(BaseModel):
    scanned: int
    ingested: int
    skipped: int
    failed: int
    products_touched: int
    errors: list[str]
   
