from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ProductSearchItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    normalized_name: str
    hsn_code: str | None
    latest_price: float | None
    latest_invoice_date: datetime | None
    supplier_name: str | None


class PriceHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    unit_price: float
    quantity: float | None
    created_at: datetime
    invoice_id: int | None
    invoice_number: str | None = None
    invoice_filename: str | None = None
    shipment_folder: str | None = None


class InventoryBalanceItem(BaseModel):
    location: str
    quantity_available: float
    updated_at: datetime


class ProductDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    normalized_name: str
    hsn_code: str | None
    latest_price: float | None
    latest_invoice_date: datetime | None
    supplier_name: str | None
    created_at: datetime
    updated_at: datetime
    price_history: list[PriceHistoryItem]
    inventory_balances: list[InventoryBalanceItem] = []


class ProductSearchResponse(BaseModel):
    query: str
    count: int
    results: list[ProductSearchItem]
