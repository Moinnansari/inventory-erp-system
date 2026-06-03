# OCR Pipeline

## Overview

The ingestion parser automatically selects **text extraction** or **OCR** per PDF. No manual flag required.

Decision logic: `backend/app/utils/pdf_text_detect.py`  
Orchestration: `backend/app/parsers/invoice_parser.py`  
OCR service: `backend/app/services/ocr_service.py`

---

## Flow Diagram

```mermaid
flowchart TD
  START[parse_invoice_pdf] --> CHECK{pdf_has_extractable_text\n>= 40 chars?}
  CHECK -->|Yes| TEXT[pdfplumber]
  TEXT --> TABLES[extract_tables per page]
  TABLES --> LINES{text line parser}
  CHECK -->|No| OCRPATH[OCR path]
  OCRPATH --> P2I[pdf2image convert_from_path]
  P2I --> PRE[OpenCV preprocess_for_ocr]
  PRE --> TESS[pytesseract image_to_string]
  TESS --> CLEAN[clean_ocr_text_block]
  CLEAN --> MERGE[merge_multiline_ocr_rows]
  MERGE --> OCRPARSE[parse_line_items_from_text ocr_mode=true]
  LINES --> FINAL[ParsedInvoice + line_items]
  OCRPARSE --> FINAL
```

---

## Step 1: Text Detection

**File:** `app/utils/pdf_text_detect.py`

```python
MIN_TEXT_CHARS = 40

def pdf_has_extractable_text(pdf_path) -> bool:
    # Sum extract_text() across all pages via pdfplumber
    # Return True if total >= 40 characters
```

Commercial Apex invoices → **text path**  
CIPL scanned PDFs → **OCR path** (0 chars extractable)

---

## Step 2: pdfplumber Flow (Text PDFs)

**File:** `app/parsers/invoice_parser.py`

1. Open PDF with pdfplumber
2. For each page:
   - `extract_tables()` — find header with `PRODUCT DESCRIPTION` + `HS CODE`
   - Map columns dynamically (description, hsn, qty, unit_price, total)
   - Parse rows into `ParsedLineItem`
3. Fallback: `parse_line_items_from_text()` with regex line matcher
4. Extract header metadata: supplier, `INV:` number, `Date:` field

**Typical success rate:** ~16–23 line items per commercial invoice.

---

## Step 3: OCR Fallback Flow (Scanned PDFs)

**File:** `app/services/ocr_service.py`

### Dependencies (system)
```bash
brew install tesseract poppler
```

### Python packages
- `pdf2image` — renders PDF pages to PIL images
- `pytesseract` — Tesseract bindings
- `Pillow` — image objects
- `opencv-python-headless` — preprocessing

### Configuration (`backend/.env`)
```env
OCR_DPI=200
# POPPLER_PATH=/opt/homebrew/opt/poppler/bin
# TESSERACT_CMD=/opt/homebrew/bin/tesseract
```

Auto-detects Poppler on macOS Homebrew paths if not in PATH.

### Tesseract config
```
--oem 3 --psm 6
```
- OEM 3: Default LSTM engine
- PSM 6: Assume uniform block of text (good for invoice tables)

---

## Step 4: OpenCV Preprocessing

**File:** `app/utils/image_preprocess.py`

Pipeline per page image:

1. **Grayscale** — `cv2.cvtColor(RGB2GRAY)`
2. **Denoise** — `fastNlMeansDenoising(h=10)`
3. **Adaptive threshold** — handles uneven scan lighting
4. **Sharpen** — 3×3 kernel filter

Output: binary PIL image → fed to Tesseract.

---

## Step 5: OCR Post-Processing

**File:** `app/utils/ocr_postprocess.py`

| Function | Purpose |
|----------|---------|
| `merge_multiline_ocr_rows()` | Join broken table rows split across lines |
| `clean_ocr_text_block()` | Remove noise lines, stop at PACKING LIST section |
| `clean_parsed_product_name()` | Strip accessory tails, OCR junk prefixes |

**File:** `app/utils/normalize.py`

| Function | Purpose |
|----------|---------|
| `clean_ocr_product_name()` | Pre-normalization cleanup |
| `normalize_product_name()` | Canonical dedup key |

OCR-specific parsing: `app/parsers/text_line_parser.py`
- `_parse_ocr_heuristic_line()` — finds 8-digit HSN in noisy lines
- `_is_valid_hsn()` — filters phone numbers misread as HSN
- Stops parsing at `PACKING LIST` section (invoice + packing list in same PDF)

---

## Extraction Fields

| Field | Source |
|-------|--------|
| Product name | Description column / OCR line before HSN |
| HSN code | 8-digit HS CODE column |
| Unit price | UNIT PRICE (USD) column |
| Quantity | QTY + unit (LTR, KG, SET, PCS) |
| Supplier | Header regex `APEX CHEMICALS...` |
| Invoice date | `Date: DD/MM/YYYY` |
| Invoice number | `INV: xxxxx` |

---

## Current Limitations

| Issue | Impact |
|-------|--------|
| OCR accuracy on CIPL scans | Fewer products extracted vs text PDFs; garbled names |
| Multiline product descriptions | e.g. AHB Hydroblast accessory text partially captured |
| Unit price vs total confusion | OCR may pick line total as unit price |
| Packing list in same PDF | Partially mitigated by section cutoff |
| No table-structure OCR | Uses line heuristics, not dedicated table OCR |
| English-only Tesseract | No multi-language invoice support |
| 200 DPI default | Higher DPI may help but increases processing time |

---

## Future Improvements

1. **Table-aware OCR** — Tesseract `--psm 4` or dedicated models (PaddleOCR, AWS Textract)
2. **Column alignment reconstruction** — cluster x-coordinates from pdfplumber char positions on scans
3. **Confidence scoring** — reject low-confidence OCR rows
4. **Invoice template profiles** — Apex commercial vs CIPL-specific parsers
5. **Human review queue** — flag low-confidence extractions in UI
6. **GPU acceleration** — for batch ingestion at scale
7. **Separate packing list parser** — don't discard second half of CIPL PDFs

---

## Testing OCR Locally

```bash
cd backend
source .venv/bin/activate
export PYTHONPATH=$(pwd)

python -c "
from pathlib import Path
from app.parsers.invoice_parser import parse_invoice_pdf
r = parse_invoice_pdf(Path('../INWARD SHIPMENTS/CIPL (BE. 1001289).pdf'))
print(r.extraction_method, len(r.line_items), r.parse_error)
for i in r.line_items[:5]:
    print(i.product_name, i.hsn_code, i.unit_price)
"
```

Expected: `extraction_method=ocr`, multiple line items.
