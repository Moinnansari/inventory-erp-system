# Changelog

All notable milestones for the Inventory ERP System.

Format based on chronological development order (newest first).

---

## [Unreleased]

### Added
- `project_memory/` documentation system (12 docs + auto-update script)
- Production-grade normalization engine with OCR cleanup
- `inventory_balances` table for future warehouse import
- Product detail page `/products/[id]`
- Deduplication script with unique index on `normalized_name`
- OCR post-processing (multiline merge, packing list cutoff)
- Frontend live API integration (mock data removed)

### Changed
- Unique product key: `normalized_name` only (was `normalized_name + hsn_code`)
- Frontend prices display USD (invoice currency)

### Fixed
- Frontend searching mock data instead of real API
- CIPL PDFs failing with "OCR required" — now auto-OCR

---

## 2026-05-20 — OCR Fallback Pipeline

### Added
- `OcrService` — pdf2image + OpenCV + Tesseract
- `pdf_text_detect.py` — automatic text vs scan detection
- `image_preprocess.py` — grayscale, denoise, threshold, sharpen
- OCR heuristic line parser for CIPL invoices
- macOS setup docs: `brew install tesseract poppler`

### Changed
- `parse_invoice_pdf()` routes scanned PDFs to OCR automatically
- Ingestion logs extraction method per file (`text` | `ocr`)

---

## 2026-05-20 — FastAPI Backend & Invoice Ingestion

### Added
- Full FastAPI backend under `backend/`
- SQLAlchemy models: `products`, `product_price_history`, `invoices`
- pdfplumber table + text line parser for commercial invoices
- `IngestionService` — recursive PDF scan of `INWARD SHIPMENTS/`
- `ProductService` — upsert with normalization
- API endpoints: search, detail, invoices, ingest, CSV/Excel export
- CLI: `scripts/ingest_invoices.py`
- Auto-ingest on startup when DB empty
- SQLite database at `backend/data/inventory.db`

### Data
- Ingested 5 PDFs from `INWARD SHIPMENTS/`
- ~40 unique products after deduplication

---

## 2026-05-20 — Frontend Product Search (Live API)

### Added
- Product Search page with debounced command-palette-style search
- TanStack Table (sort, paginate, select, sticky header)
- Recent searches (Zustand persisted)
- React Query integration with FastAPI
- Empty/error/loading states
- `src/lib/api-client.ts`, `src/services/products.ts`

### Removed
- Mock product data (`src/services/mock/products.mock.ts`)

---

## 2026-05-20 — Frontend Scaffold

### Added
- Next.js 16 App Router project with TypeScript + Tailwind v4
- ERP shell: sidebar, top navbar, dark/light theme
- shadcn-style UI components (button, card, input, dialog, etc.)
- Dashboard placeholder page
- Framer Motion, Recharts, Lucide icons
- Project structure: `src/features/`, `src/components/`, `src/hooks/`

---

## 2026-05-20 — Initial Repository

### Added
- Git repository: `Moinnansari/inventory-erp-system`
- Initial commit: `e5dc9ee` — Initial ERP system with OCR invoice ingestion and search
- Root README, backend README
- `.gitignore` for node_modules, venv, database, invoice PDFs

---

## Auto-generated metadata

<!-- auto:changelog-meta -->
- **Last doc update:** 2026-06-03 07:10 UTC
- **Latest git commit:** `e5dc9ee Initial ERP system with OCR invoice ingestion and search`
<!-- /auto:changelog-meta -->
