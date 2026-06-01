import io
from typing import Annotated

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.schemas.product import (
    InventoryBalanceItem,
    PriceHistoryItem,
    ProductDetailResponse,
    ProductSearchItem,
    ProductSearchResponse,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])
product_service = ProductService()


@router.get("/search", response_model=ProductSearchResponse)
def search_products(
    q: Annotated[str, Query(description="Search by product name, HSN, or supplier")] = "",
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    db: Session = Depends(db_session),
) -> ProductSearchResponse:
    results = product_service.repo.search(db, q, limit=limit)
    return ProductSearchResponse(
        query=q,
        count=len(results),
        results=[ProductSearchItem.model_validate(p) for p in results],
    )


@router.get("/export/csv")
def export_products_csv(
    q: str = "",
    db: Session = Depends(db_session),
) -> StreamingResponse:
    products = product_service.repo.search(db, q, limit=5000)
    df = pd.DataFrame(
        [
            {
                "Product Name": p.product_name,
                "Normalized Name": p.normalized_name,
                "HSN Code": p.hsn_code,
                "Latest Price": p.latest_price,
                "Latest Invoice Date": p.latest_invoice_date,
                "Supplier": p.supplier_name,
            }
            for p in products
        ]
    )
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=products.csv"},
    )


@router.get("/export/excel")
def export_products_excel(
    q: str = "",
    db: Session = Depends(db_session),
) -> StreamingResponse:
    products = product_service.repo.search(db, q, limit=5000)
    df = pd.DataFrame(
        [
            {
                "Product Name": p.product_name,
                "Normalized Name": p.normalized_name,
                "HSN Code": p.hsn_code,
                "Latest Price": p.latest_price,
                "Latest Invoice Date": p.latest_invoice_date,
                "Supplier": p.supplier_name,
            }
            for p in products
        ]
    )
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Products")
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=products.xlsx"},
    )


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product(
    product_id: int,
    db: Session = Depends(db_session),
) -> ProductDetailResponse:
    product = product_service.repo.get_with_history(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    history: list[PriceHistoryItem] = []
    for row in product.price_history:
        inv = row.invoice
        history.append(
            PriceHistoryItem(
                id=row.id,
                unit_price=row.unit_price,
                quantity=row.quantity,
                created_at=row.created_at,
                invoice_id=row.invoice_id,
                invoice_number=inv.invoice_number if inv else None,
                invoice_filename=inv.filename if inv else None,
                shipment_folder=inv.shipment_folder if inv else None,
            )
        )

    inventory = [
        InventoryBalanceItem(
            location=b.location,
            quantity_available=b.quantity_available,
            updated_at=b.updated_at,
        )
        for b in (product.inventory_balances or [])
    ]

    return ProductDetailResponse(
        id=product.id,
        product_name=product.product_name,
        normalized_name=product.normalized_name,
        hsn_code=product.hsn_code,
        latest_price=product.latest_price,
        latest_invoice_date=product.latest_invoice_date,
        supplier_name=product.supplier_name,
        created_at=product.created_at,
        updated_at=product.updated_at,
        price_history=history,
        inventory_balances=inventory,
    )
