# Project Overview — Inventory ERP System

## Purpose

The **Inventory ERP System** is an internal **Product Intelligence & Invoice-Driven Pricing Platform** for a logistics and chemical products company (Apex Chemicals ecosystem).

It is **not** a generic CRM. The core value is:

- Turning commercial invoice PDFs into a searchable product catalog
- Maintaining authoritative **latest prices** from invoices
- Preserving full **price history** per product
- Preparing for **warehouse inventory** integration (location + quantity)

## Business Workflow

```mermaid
flowchart LR
  A[Commercial Invoice PDFs] --> B[Ingestion Pipeline]
  B --> C[SQLite Database]
  C --> D[FastAPI Search API]
  D --> E[Next.js Dashboard]
  F[Future: Inventory Excel] --> C
  E --> G[Procurement / Warehouse Users]
```

1. **Invoices arrive** — PDFs placed under `INWARD SHIPMENTS/` (supports nested folders).
2. **Ingestion runs** — Backend scans all PDFs recursively, extracts line items, normalizes product names, deduplicates.
3. **Database is built** — Products, price history, and invoice metadata stored in SQLite.
4. **Users search** — Frontend queries live API for product name, HSN, price, supplier, invoice date.
5. **Future: Inventory import** — Excel/CSV stock files will populate `inventory_balances` per warehouse location.

## Invoice Ingestion (Source of Truth)

Invoices are the **only** source of product and pricing data. There is no dummy/seed catalog.

Pipeline steps:

1. Recursively scan `INWARD SHIPMENTS/**/*.pdf`
2. Detect text vs scanned PDF
3. Extract line items (pdfplumber tables/text **or** OCR fallback)
4. Clean & normalize product names (`APEX-MOTC` → `APEX MOTC`)
5. Upsert product by `normalized_name` (unique)
6. Append `product_price_history` row linked to source invoice
7. Update `latest_price` and `latest_invoice_date` when invoice is newer

Trigger ingestion:

```bash
python backend/scripts/ingest_invoices.py
# or
curl -X POST http://localhost:8000/ingest
```

## Product Search

Users search by partial name, HSN, or supplier:

```
GET /products/search?q=apex+122
```

Frontend (`/products`) provides:

- Debounced command-palette-style search bar
- TanStack Table with sorting, pagination, row selection
- Product detail page at `/products/{id}` with price & invoice history

## Inventory Integration (Planned)

Schema is prepared (`inventory_balances` table):

| Future file column | Maps to |
|--------------------|---------|
| Product Name | `products.normalized_name` |
| Location | `inventory_balances.location` |
| Quantity Available | `inventory_balances.quantity_available` |

Not yet wired to UI or import scripts.

## System Goals

| Goal | Status |
|------|--------|
| Invoice-driven product catalog | ✅ Done |
| OCR for scanned CIPL invoices | ✅ Done (quality varies) |
| Normalized deduplicated products | ✅ Done |
| Instant ERP-style search | ✅ Done |
| Price history & invoice traceability | ✅ Done |
| Warehouse inventory import | 🔲 Schema only |
| Full dashboard analytics | 🔲 Placeholder page |
| Auth, uploads UI, reports UI | 🔲 Not built |
| Production deployment | 🔲 Not deployed |

## Repository

- **GitHub:** https://github.com/Moinnansari/inventory-erp-system.git
- **Branch:** `main`
- **Local path:** `/Users/moin/Desktop/inventory-erp-frontend`

## Key Stakeholder Use Case

> User searches **"APEX MOTOR"** or **"APEX-122"** and instantly sees latest USD price, HSN code, supplier, latest invoice date, and full price/invoice history.
