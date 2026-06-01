from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.schemas.invoice import IngestionResponse
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/ingest", tags=["ingestion"])
ingestion_service = IngestionService()


@router.post("", response_model=IngestionResponse)
def trigger_ingestion(db: Session = Depends(db_session)) -> IngestionResponse:
    report = ingestion_service.ingest_all(db)
    return IngestionResponse(
        scanned=report.scanned,
        ingested=report.ingested,
        skipped=report.skipped,
        failed=report.failed,
        products_touched=report.products_touched,
        errors=report.errors,
    )
