import logging
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.invoice import Invoice
from app.parsers.invoice_parser import parse_invoice_pdf
from app.services.product_service import ProductService
from app.utils.pdf_scanner import scan_invoice_pdfs, shipment_folder_for

logger = logging.getLogger(__name__)


@dataclass
class IngestionReport:
    scanned: int = 0
    ingested: int = 0
    skipped: int = 0
    failed: int = 0
    products_touched: int = 0
    errors: list[str] = field(default_factory=list)


class IngestionService:
    def __init__(self) -> None:
        self.products = ProductService()

    def ingest_all(self, db: Session, root: Path | None = None) -> IngestionReport:
        report = IngestionReport()
        pdfs = scan_invoice_pdfs(root)
        report.scanned = len(pdfs)

        for pdf_path in pdfs:
            try:
                touched = self._ingest_single(db, pdf_path)
                if touched > 0:
                    report.ingested += 1
                    report.products_touched += touched
                else:
                    report.skipped += 1
            except Exception as exc:
                report.failed += 1
                msg = f"{pdf_path.name}: {exc}"
                report.errors.append(msg)
                logger.exception(msg)

        db.commit()
        return report

    def _ingest_single(self, db: Session, pdf_path: Path) -> int:
        file_path = str(pdf_path.resolve())
        existing = db.query(Invoice).filter(Invoice.file_path == file_path).first()

        parsed = parse_invoice_pdf(pdf_path)
        shipment = shipment_folder_for(pdf_path)

        logger.info(
            "Parsed %s via %s (%s line items)",
            pdf_path.name,
            parsed.extraction_method,
            len(parsed.line_items),
        )

        if parsed.parse_error and not parsed.line_items:
            if existing:
                existing.status = "failed"
                existing.error_message = (
                    f"[{parsed.extraction_method}] {parsed.parse_error}"
                )
                existing.line_count = 0
                db.flush()
                return 0

            invoice = Invoice(
                file_path=file_path,
                filename=pdf_path.name,
                shipment_folder=shipment,
                supplier_name=parsed.supplier_name,
                invoice_number=parsed.invoice_number,
                invoice_date=parsed.invoice_date,
                status="failed",
                error_message=f"[{parsed.extraction_method}] {parsed.parse_error}",
                line_count=0,
            )
            db.add(invoice)
            db.flush()
            return 0

        if existing:
            # Re-ingest: remove prior line items for this invoice
            for item in existing.line_items:
                db.delete(item)
            invoice = existing
            invoice.status = "completed"
            invoice.error_message = None
        else:
            invoice = Invoice(
                file_path=file_path,
                filename=pdf_path.name,
                shipment_folder=shipment,
                supplier_name=parsed.supplier_name,
                invoice_number=parsed.invoice_number,
                invoice_date=parsed.invoice_date,
                status="completed",
            )
            db.add(invoice)
            db.flush()

        invoice.supplier_name = parsed.supplier_name or invoice.supplier_name
        invoice.invoice_number = parsed.invoice_number or invoice.invoice_number
        invoice.invoice_date = parsed.invoice_date or invoice.invoice_date
        invoice.shipment_folder = shipment
        invoice.line_count = len(parsed.line_items)

        count = 0
        for line in parsed.line_items:
            self.products.upsert_from_invoice_line(
                db,
                product_name=line.product_name,
                hsn_code=line.hsn_code,
                unit_price=line.unit_price,
                quantity=line.quantity,
                supplier_name=parsed.supplier_name,
                invoice_date=parsed.invoice_date,
                invoice_id=invoice.id,
            )
            count += 1

        db.flush()
        return count
