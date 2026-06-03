# Backend Structure

Framework: **FastAPI** · **SQLAlchemy 2.x** · **SQLite** · **Python 3.11+**

---

## Directory Tree

<!-- auto:backend-tree -->
```
backend/app/
  __init__.py
  api/
    __init__.py
    deps.py
    ingest.py
    invoices.py
    products.py
    router.py
  core/
    config.py
    logging.py
  database/
    base.py
    session.py
  main.py
  models/
    __init__.py
    inventory.py
    invoice.py
    product.py
  parsers/
    __init__.py
    invoice_parser.py
    text_line_parser.py
    types.py
  schemas/
    invoice.py
    product.py
  services/
    ingestion_service.py
    ocr_service.py
    product_service.py
  utils/
    image_preprocess.py
    normalize.py
    ocr_postprocess.py
    pdf_scanner.py
    pdf_text_detect.py
```
<!-- /auto:backend-tree -->

---

## Services

### IngestionService
**File:** `app/services/ingestion_service.py`

| Method | Description |
|--------|-------------|
| `ingest_all(db, root?)` | Scan all PDFs, parse, upsert, return report |
| `_ingest_single(db, path)` | Process one PDF; handle re-ingest |

Re-ingest behavior: deletes prior price history rows for that invoice, re-parses, re-upserts.

### ProductService
**File:** `app/services/product_service.py`

| Method | Description |
|--------|-------------|
| `upsert_from_invoice_line(...)` | Normalize name, find/create product, append history |

Uses `ProductRepository` for DB queries.

### OcrService
**File:** `app/services/ocr_service.py`

| Method | Description |
|--------|-------------|
| `extract_text_from_pdf(path)` | Full OCR pipeline per page |
| `is_available()` | Check tesseract installed |

---

## Repository Pattern

**ProductRepository** (in `product_service.py`):

| Method | Description |
|--------|-------------|
| `get_by_normalized(db, name)` | Lookup by unique normalized_name |
| `search(db, q, limit)` | ILIKE search across name/HSN/supplier |
| `get_with_history(db, id)` | Eager load price_history + invoices + inventory |

---

## Models (SQLAlchemy)

| Model | Table | File |
|-------|-------|------|
| `Product` | products | models/product.py |
| `ProductPriceHistory` | product_price_history | models/product.py |
| `Invoice` | invoices | models/invoice.py |
| `InventoryBalance` | inventory_balances | models/inventory.py |

---

## Schemas (Pydantic)

| Schema | Purpose |
|--------|---------|
| `ProductSearchItem` | Search result row |
| `ProductSearchResponse` | Search API wrapper |
| `ProductDetailResponse` | Detail with history + inventory |
| `PriceHistoryItem` | Single price record |
| `InventoryBalanceItem` | Warehouse qty row |
| `InvoiceListItem` | Invoice list row |
| `IngestionResponse` | POST /ingest result |

---

## Parsers

| Module | Role |
|--------|------|
| `invoice_parser.py` | Entry point `parse_invoice_pdf()` — text vs OCR routing |
| `text_line_parser.py` | Regex parsers for table rows and OCR heuristics |
| `types.py` | `ParsedInvoice`, `ParsedLineItem` dataclasses |

Extraction methods tracked on `ParsedInvoice.extraction_method`: `text` | `ocr` | `failed`

---

## Configuration

**File:** `app/core/config.py`

| Setting | Env var | Default |
|---------|---------|---------|
| database_url | DATABASE_URL | sqlite:///backend/data/inventory.db |
| invoices_root | INVOICES_ROOT | ../INWARD SHIPMENTS |
| api_host | API_HOST | 0.0.0.0 |
| api_port | API_PORT | 8000 |
| cors_origins | CORS_ORIGINS | localhost:3000 |
| poppler_path | POPPLER_PATH | auto-detect Homebrew |
| tesseract_cmd | TESSERACT_CMD | system PATH |
| ocr_dpi | OCR_DPI | 200 |

---

## Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `ingest_invoices.py` | `python scripts/ingest_invoices.py` | Batch ingest all PDFs |
| `deduplicate_products.py` | `python scripts/deduplicate_products.py` | Merge duplicates, fix indexes |
| `run_dev.sh` | `./scripts/run_dev.sh` | Start uvicorn with reload |

---

## Startup Lifecycle

`main.py` lifespan hook:

1. `setup_logging()`
2. `init_db()` — create tables if missing
3. If product count == 0 and invoices folder exists → auto-ingest

---

## Dependencies

<!-- auto:pip-deps -->
- `fastapi>=0.115.0`
- `uvicorn[standard]>=0.32.0`
- `sqlalchemy>=2.0.36`
- `pydantic>=2.10.0`
- `pydantic-settings>=2.6.0`
- `pdfplumber>=0.11.4`
- `pandas>=2.2.3`
- `python-multipart>=0.0.17`
- `openpyxl>=3.1.5`
- `pytesseract>=0.3.13`
- `pdf2image>=1.17.0`
- `Pillow>=11.0.0`
- `opencv-python-headless>=4.10.0`
<!-- /auto:pip-deps -->
