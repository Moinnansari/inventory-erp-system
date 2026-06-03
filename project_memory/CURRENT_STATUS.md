# Current Status

> Last auto-scan: run `python scripts/update_project_memory.py` to refresh the **Auto-generated snapshot** section below.

## Summary

| Area | Status |
|------|--------|
| Backend API | ✅ Running (FastAPI + SQLite) |
| Invoice ingestion | ✅ Working (text + OCR) |
| Product normalization & dedup | ✅ Working |
| Frontend product search | ✅ Live API connected |
| Product detail page | ✅ `/products/[id]` |
| Inventory import | 🔲 Schema only |
| Dashboard / Uploads / Reports / Auth pages | 🔲 Not implemented |
| Production deployment | 🔲 Not done |

---

## Completed

### Backend
- [x] FastAPI application with CORS, health check, OpenAPI docs
- [x] SQLite database with SQLAlchemy models
- [x] Recursive PDF scanner for `INWARD SHIPMENTS/`
- [x] pdfplumber text/table extraction for commercial invoices
- [x] OCR fallback (pdf2image + OpenCV + Tesseract) for scanned CIPL PDFs
- [x] Product normalization engine (`normalize_product_name`, OCR cleanup)
- [x] Unique product constraint on `normalized_name`
- [x] Price history linked to invoices
- [x] Deduplication script (`backend/scripts/deduplicate_products.py`)
- [x] API: search, detail, invoices list, ingest, CSV/Excel export
- [x] Auto-ingest on startup when DB is empty
- [x] `inventory_balances` table (future stock import)

### Frontend
- [x] Next.js 16 App Router + TypeScript + Tailwind v4
- [x] ERP shell (sidebar, top bar, dark/light theme)
- [x] Product Search page with debounced suggestions, filters, TanStack Table
- [x] Product detail page with price chart & invoice history
- [x] React Query for API data fetching
- [x] Zustand for recent searches (persisted)
- [x] Mock data **removed** — all product data from API
- [x] Empty/error/loading states

### Documentation
- [x] `backend/README.md`, root `README.md`
- [x] `project_memory/` system (this folder)

---

## Partially Completed

| Feature | What exists | What's missing |
|---------|-------------|----------------|
| OCR pipeline | Works on CIPL scans | Lower accuracy vs text PDFs; multiline names still noisy |
| Dashboard | Placeholder KPI cards | Real stats, charts, recent uploads |
| Inventory | DB table + API field on detail | Import script, UI, live quantities in search |
| Export | Backend CSV/Excel endpoints | Frontend buttons wired to backend export URLs |
| Mobile UX | Responsive shell | Sidebar mobile drawer not fully polished |
| Command palette (⌘K) | Hint in search bar | Global hotkey not implemented |

---

## Not Yet Implemented

- [ ] Auth pages (Login, Forgot Password)
- [ ] PDF Upload page (drag-drop UI — ingestion is CLI/API only)
- [ ] Inventory page with warehouse grouping
- [ ] Reports page (download reports UI)
- [ ] Settings page
- [ ] Inventory Excel import service
- [ ] PostgreSQL migration for production
- [ ] Docker / CI/CD
- [ ] Authentication on API
- [ ] Real-time WebSocket inventory updates

---

## GitHub Repository Status

<!-- auto:git-status -->
- **Remote:** `https://github.com/Moinnansari/inventory-erp-system.git`
- **Branch:** `main`
- **Latest commit:** `e5dc9ee Initial ERP system with OCR invoice ingestion and search`
- **Working tree:** `## main...origin/main
 M README.md
?? "INWARD SHIPMENTS/"
?? project_memory/
?? scripts/`
<!-- /auto:git-status -->

---

## Local Setup Status

<!-- auto:local-setup -->
| Component | Path | Notes |
|-----------|------|-------|
| Project root | `/Users/moin/Desktop/inventory-erp-frontend` | Primary working copy |
| Backend venv | `backend/.venv` | Python 3.12 |
| Database | `backend/data/inventory.db` | Created after ingest (~40 products after dedup) |
| Invoice PDFs | `INWARD SHIPMENTS/` | 5 PDFs (3 commercial text, 2 CIPL scanned) |
| Frontend env | `.env.local` | `NEXT_PUBLIC_API_URL=http://localhost:8000` |
| Backend env | `backend/.env` | SQLite, invoices root, OCR settings |
<!-- /auto:local-setup -->

---

## Auto-generated snapshot

<!-- auto:snapshot -->
_Last updated: 2026-06-03 07:10 UTC_

| Metric | Value |
|--------|-------|
| Backend Python files (app/) | 30 |
| Frontend TS/TSX files (src/) | 29 |
| API endpoints | 7 |
| DB tables | 4 (inventory_balances, invoices, product_price_history, products) |
| Products in SQLite | 40 |
| npm dependencies | 44 |
| pip dependencies | 13 |
| Git branch | main |
| Latest commit | e5dc9ee Initial ERP system with OCR invoice ingestion and search |
<!-- /auto:snapshot -->
