# Inventory ERP Backend

Production-grade **invoice-driven** inventory intelligence API built with FastAPI, SQLAlchemy, and `pdfplumber`.

Invoices under `INWARD SHIPMENTS/` are the **source of truth**. The database is populated exclusively via the ingestion pipeline (no dummy seed data).

## Tech stack

- Python 3.11+
- FastAPI + Uvicorn
- SQLAlchemy 2.x
- SQLite (`backend/data/inventory.db`)
- pdfplumber, pandas, pydantic
- **OCR fallback:** pytesseract, pdf2image, OpenCV, Pillow (for scanned CIPL invoices)

## macOS system dependencies (OCR)

Required for image-based / scanned PDFs:

```bash
brew install tesseract
brew install poppler
```

Verify:

```bash
tesseract --version
pdfinfo -v
```

Optional `.env` overrides:

```env
POPPLER_PATH=/opt/homebrew/opt/poppler/bin
TESSERACT_CMD=/opt/homebrew/bin/tesseract
OCR_DPI=200
```

## Folder structure

```
backend/
├── app/
│   ├── api/           # FastAPI routers
│   ├── core/          # Config, logging
│   ├── database/      # Engine, session, Base
│   ├── models/        # SQLAlchemy models
│   ├── parsers/       # PDF invoice extraction
│   ├── schemas/       # Pydantic response models
│   ├── services/      # Business logic
│   ├── utils/         # Normalization, PDF scanner
│   └── main.py
├── scripts/
│   ├── ingest_invoices.py
│   └── run_dev.sh
├── data/
│   └── inventory.db   # Created after first ingest
├── requirements.txt
├── .env
└── README.md
```

## Database design

### `products`
| Column | Description |
|--------|-------------|
| product_name | Display name from invoice |
| normalized_name | Uppercase deduplicated key |
| hsn_code | HS code |
| latest_price | Most recent invoice unit price |
| latest_invoice_date | Date of latest invoice |
| supplier_name | Supplier from invoice header |

Unique index on `(normalized_name, hsn_code)` prevents duplicates like `APEX-MOTC`, `Apex Motc`, `apex motc`.

### `product_price_history`
Full price trail per product, linked to source invoice.

### `invoices`
Tracks every scanned PDF (path, supplier, invoice number/date, status, errors).

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Configure `.env` if needed:

```env
INVOICES_ROOT=../INWARD SHIPMENTS
DATABASE_URL=sqlite:///data/inventory.db
```

## Database maintenance

### Deduplicate products (run after changing normalization rules)

```bash
export PYTHONPATH=$(pwd)
python scripts/deduplicate_products.py
```

This will:
- Recompute `normalized_name` for all products
- Merge duplicates (preserving price history + invoice links)
- Apply unique index on `normalized_name`

### Re-ingest all invoices

```bash
python scripts/ingest_invoices.py
```

## Ingest invoices

Place PDFs under project root:

```
inventory-erp-frontend/
└── INWARD SHIPMENTS/
    ├── Apex First Shipment/
    │   └── invoice1.pdf
    └── Commercial Invoice ....pdf
```

Run ingestion (recursive scan):

```bash
cd backend
source .venv/bin/activate
export PYTHONPATH=$(pwd)
python scripts/ingest_invoices.py
```

Or trigger via API after server start:

```bash
curl -X POST http://localhost:8000/ingest
```

## Text vs OCR ingestion (automatic)

The parser chooses the method **without manual steps**:

| PDF type | Method | Library |
|----------|--------|---------|
| Selectable text / tables | `text` | pdfplumber |
| Scanned / image-only (e.g. CIPL) | `ocr` | pdf2image + OpenCV preprocess + Tesseract |

Pipeline for OCR:

1. Detect missing extractable text
2. Convert pages to images (`pdf2image`)
3. Preprocess: grayscale → denoise → adaptive threshold → sharpen
4. Run Tesseract OCR
5. Parse product rows with OCR-tolerant regex (same product normalization + DB upsert)

Re-ingest after adding invoices:

```bash
python scripts/ingest_invoices.py
# or
curl -X POST http://localhost:8000/ingest
```

## Run API server

```bash
cd backend
chmod +x scripts/run_dev.sh
./scripts/run_dev.sh
```

Open docs: http://localhost:8000/docs

## API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/products/search?q=apex` | Instant product search |
| GET | `/products/{id}` | Product + price + invoice history |
| GET | `/invoices` | All ingested invoices |
| POST | `/ingest` | Re-scan and ingest all PDFs |
| GET | `/products/export/csv?q=` | CSV export |
| GET | `/products/export/excel?q=` | Excel export |

### Search example

```bash
curl "http://localhost:8000/products/search?q=apex%20motc"
```

## Normalization rules

`normalize_product_name()`:
- Uppercase
- Trim / collapse spaces
- Replace `-` and `_` with spaces
- Strip special characters

Example: `APEX-MOTC` → `APEX MOTC`

## Run frontend

```bash
cd ..   # project root
npm install
npm run dev
```

Point frontend API base URL to `http://localhost:8000` when integrating live data.

## Architecture

- **Parser layer** (`parsers/`) — PDF table + text extraction
- **Service layer** (`services/`) — ingestion + product upsert
- **Repository pattern** — `ProductRepository` for queries
- **API layer** — thin FastAPI routers
- **Dependency injection** — DB session per request
