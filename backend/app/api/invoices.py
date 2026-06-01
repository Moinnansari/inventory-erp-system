from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.models.invoice import Invoice
from app.schemas.invoice import InvoiceListItem, InvoiceListResponse

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.get("", response_model=InvoiceListResponse)
def list_invoices(
    db: Session = Depends(db_session),
) -> InvoiceListResponse:
    rows = (
        db.query(Invoice)
        .order_by(Invoice.invoice_date.desc().nullslast(), Invoice.ingested_at.desc())
        .all()
    )
    return InvoiceListResponse(
        count=len(rows),
        results=[InvoiceListItem.model_validate(r) for r in rows],
    )
