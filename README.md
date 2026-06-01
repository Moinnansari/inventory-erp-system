# Inventory ERP — Product Intelligence Platform

Enterprise inventory search and invoice-driven pricing system.

## Project layout

```
inventory-erp-frontend/
├── INWARD SHIPMENTS/     # Invoice PDFs (source of truth)
├── backend/              # FastAPI + SQLite API
├── src/                  # Next.js frontend dashboard
└── public/
```

## Quick start

### 1. Backend (invoice ingestion + search API)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=$(pwd)
python scripts/ingest_invoices.py
./scripts/run_dev.sh
```

API: http://localhost:8000/docs

### 2. Frontend

```bash
npm install
npm run dev
```

App: http://localhost:3000

## Core workflow

1. Drop commercial invoice PDFs under `INWARD SHIPMENTS/` (nested folders supported).
2. Run ingestion (`python scripts/ingest_invoices.py` or `POST /ingest`).
3. Database is built from real invoice line items — **no dummy data**.
4. Search products instantly via `GET /products/search?q=apex`.

See [backend/README.md](backend/README.md) for full API and database documentation.

### Database cleanup (deduplicate products)

After changing normalization rules:

```bash
cd backend
export PYTHONPATH=$(pwd)
python scripts/deduplicate_products.py
```

### OCR for scanned invoices (CIPL)

On macOS install once:

```bash
brew install tesseract poppler
```

The backend automatically uses **pdfplumber** for text PDFs and **Tesseract OCR** for scanned/image PDFs.
