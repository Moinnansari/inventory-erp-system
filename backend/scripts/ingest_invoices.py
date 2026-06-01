#!/usr/bin/env python3
"""CLI script to ingest all invoice PDFs into the SQLite database."""

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.core.logging import setup_logging
from app.database.session import SessionLocal, init_db
from app.services.ingestion_service import IngestionService


def main() -> None:
    setup_logging()
    init_db()
    db = SessionLocal()
    try:
        report = IngestionService().ingest_all(db)
        print("Ingestion complete")
        print(f"  Scanned: {report.scanned}")
        print(f"  Ingested: {report.ingested}")
        print(f"  Skipped: {report.skipped}")
        print(f"  Failed: {report.failed}")
        print(f"  Products touched: {report.products_touched}")
        if report.errors:
            print("  Errors:")
            for err in report.errors:
                print(f"    - {err}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
