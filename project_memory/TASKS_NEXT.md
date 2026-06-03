# Tasks Next — Prioritized Roadmap

---

## Phase 1 — OCR & Parser Accuracy (Current Priority)

**Goal:** Match text-PDF extraction quality on CIPL scanned invoices.

| # | Task | Priority | Effort |
|---|------|----------|--------|
| 1.1 | Improve OCR unit price extraction (distinguish unit vs total) | P0 | Medium |
| 1.2 | Add Tesseract `--psm 4` table mode experiment | P1 | Small |
| 1.3 | Strip accessory tails more aggressively (AHB Hydroblast pattern) | P1 | Small |
| 1.4 | Parse packing list section separately for qty/weight data | P2 | Medium |
| 1.5 | OCR confidence threshold — reject low-quality rows | P2 | Medium |
| 1.6 | Unit tests for `normalize_product_name()` with real examples | P1 | Small |
| 1.7 | Invoice template profiles (Commercial vs CIPL) | P2 | Large |

**Success criteria:** CIPL PDFs extract >80% of line items vs manual count.

---

## Phase 2 — Inventory Integration

**Goal:** Connect warehouse stock files to product catalog.

| # | Task | Priority | Effort |
|---|------|----------|--------|
| 2.1 | Build `scripts/import_inventory.py` (Excel/CSV) | P0 | Medium |
| 2.2 | Map import rows via `normalized_name` | P0 | Small |
| 2.3 | Populate `inventory_balances` table | P0 | Small |
| 2.4 | Expose inventory in search API response | P1 | Small |
| 2.5 | Frontend: show qty + location in search table | P1 | Medium |
| 2.6 | Frontend: Inventory page with warehouse grouping | P1 | Large |
| 2.7 | Low stock alerts (threshold config) | P2 | Medium |

**Success criteria:** User searches "APEX MOTC" and sees Mumbai qty + latest price.

---

## Phase 3 — Dashboard Analytics & Reporting

**Goal:** Complete internal ERP dashboard experience.

| # | Task | Priority | Effort |
|---|------|----------|--------|
| 3.1 | Dashboard KPIs from real DB (product count, low stock, ingest stats) | P1 | Medium |
| 3.2 | Recent invoice uploads widget | P1 | Medium |
| 3.3 | Price movement chart (Recharts) | P2 | Medium |
| 3.4 | Reports page — download CSV/Excel via backend | P1 | Small |
| 3.5 | PDF Upload page UI → triggers POST /ingest | P2 | Large |
| 3.6 | Settings page (theme, notifications) | P3 | Medium |

---

## Phase 4 — Production Deployment

**Goal:** Secure, scalable production environment.

| # | Task | Priority | Effort |
|---|------|----------|--------|
| 4.1 | PostgreSQL migration + Alembic | P0 | Large |
| 4.2 | Docker Compose (frontend + backend + postgres) | P1 | Medium |
| 4.3 | API authentication (JWT) | P0 | Large |
| 4.4 | Auth pages (Login, Forgot Password) | P1 | Medium |
| 4.5 | Nginx reverse proxy + SSL | P1 | Medium |
| 4.6 | GitHub Actions CI (lint, test, build) | P2 | Medium |
| 4.7 | Scheduled ingestion (cron/Celery) | P2 | Medium |
| 4.8 | Sentry error monitoring | P3 | Small |
| 4.9 | Incremental ingest (only changed PDFs) | P2 | Medium |

**Success criteria:** Deployed URL accessible to internal team with auth.

---

## Backlog / Nice to Have

- Global ⌘K command palette
- Mobile sidebar hamburger menu
- Product image placeholders from HSN category
- Multi-currency support (SGD invoices)
- WebSocket live inventory updates
- Admin UI for manual product corrections
- Export selected rows from frontend table
- PostgreSQL full-text search for faster queries at scale

---

## How to Use This File

1. Pick tasks from the current phase
2. Mark completed items with date in CHANGELOG.md
3. Move blockers to KNOWN_ISSUES.md
4. Run `python scripts/update_project_memory.py` after major changes

---

## Auto-generated task context

<!-- auto:tasks-context -->
| Metric | Current |
|--------|---------|
| Products in DB | 40 |
| Frontend pages built | 4 (/, /dashboard, /products, /products/[id]) |
| Frontend pages missing | 5 (auth×2, uploads, inventory, reports, settings) |
| API endpoints | 7 |
| Test coverage | None |
<!-- /auto:tasks-context -->
