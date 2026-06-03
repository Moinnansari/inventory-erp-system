# Known Issues

Documented problems as of the current codebase. Update this file when issues are fixed.

---

## OCR Quality

| Issue | Severity | Details |
|-------|----------|---------|
| CIPL scanned PDFs extract fewer products | High | Text PDFs yield 16–23 items; CIPL OCR yields ~1–4 items |
| Garbled product names from OCR | Medium | e.g. `« 418 Concentrate`, `JAWT` instead of `AWT` |
| Unit price vs total price confusion | Medium | OCR lines like `\|2 229 3,667.76` may pick wrong value |
| Long multiline descriptions | Medium | AHB Hydroblast accessory text partially captured before cleanup |
| Packing list section noise | Low | Partially fixed by cutting at "PACKING LIST" marker |
| Phone numbers misread as HSN | Low | Mitigated by `_is_valid_hsn()` chapter validation |

---

## Parsing Edge Cases

| Issue | Details |
|-------|---------|
| Products with same name, different HSN | Now merged to one row by `normalized_name`; HSN from latest invoice |
| Generic names like "418 Concentrate" | Multiple distinct products may share generic OCR names |
| Re-ingest duplicates history | Re-ingesting same invoice deletes old history rows for that invoice then re-adds |
| `DI WATER COLUMN SYSTEM` high unit price | $1,400 is correct per invoice (equipment SET, not per-liter) |
| Multipage CIPL (invoice + packing list) | Only commercial invoice section parsed for line items |

---

## Missing Features

| Feature | Status |
|---------|--------|
| Inventory Excel import | Schema exists; no import service or UI |
| Live warehouse quantities in search | `quantityAvailable` always 0 in frontend search |
| PDF Upload UI page | Ingestion is CLI/API only |
| Auth / login | No authentication on frontend or API |
| Dashboard real data | Placeholder KPI cards |
| Reports page | Backend export exists; no frontend page |
| Settings page | Not built |
| Global ⌘K command palette | Hint shown but hotkey not wired |
| Mobile sidebar drawer | Sidebar hidden on mobile without hamburger menu |
| PostgreSQL / Alembic | SQLite only; no migration framework |

---

## Database / Data Integrity

| Issue | Details |
|-------|---------|
| No Alembic migrations | Schema changes require manual DB handling |
| Dedup may change product IDs | Frontend bookmarks to merged IDs return 404 |
| `INWARD SHIPMENTS/` not in git | Must manually copy PDFs on new environments |
| Legacy index `ix_products_normalized_hsn` | Deduplicate script drops it; may exist on old DBs |

---

## Frontend

| Issue | Details |
|-------|---------|
| Prices shown as USD | Invoice prices are USD; UI previously showed ₹ symbol (fixed to $) |
| Export CSV button | Exports client-side from search results, not backend `/products/export/csv` |
| Stock status badges | Always "in_stock" in search (no inventory data yet) |
| Product detail 404 after dedup | Merged product IDs no longer valid |

---

## Security (Production Blockers)

| Issue | Details |
|-------|---------|
| No API authentication | All endpoints public |
| No rate limiting | Search/ingest open to abuse |
| CORS allows localhost only | Must update for production domain |
| Invoice PDF paths exposed | `/invoices` returns absolute file paths |

---

## Performance

| Issue | Details |
|-------|---------|
| OCR is slow | ~10–15 seconds per scanned PDF page |
| Full re-ingest on POST /ingest | No incremental/changed-file-only scan |
| SQLite concurrency | Not suitable for multi-user production writes |

---

## Environment-Specific

| Issue | Details |
|-------|---------|
| Poppler not in PATH on fresh Mac | Requires `brew install poppler` or POPPLER_PATH |
| Python venv required | System Python lacks dependencies |
| Next.js 16 / React 19 | Newer than original spec (Next 14); working but differs from initial brief |

---

## Workarounds

```bash
# Fix duplicates
python backend/scripts/deduplicate_products.py

# Re-ingest all invoices
curl -X POST http://localhost:8000/ingest

# Test single PDF parse
cd backend && python -c "
from pathlib import Path
from app.parsers.invoice_parser import parse_invoice_pdf
print(parse_invoice_pdf(Path('../INWARD SHIPMENTS/your.pdf')))
"
```

---

## Reporting New Issues

Add entries here with: **Issue**, **Severity**, **Steps to reproduce**, **Expected vs actual**.

Then add corresponding task to `TASKS_NEXT.md`.
