# Database Schema

Database file: `backend/data/inventory.db`  
ORM: SQLAlchemy 2.x  
Created via: `init_db()` → `Base.metadata.create_all()`

---

## Entity Relationship Diagram

```mermaid
erDiagram
  products ||--o{ product_price_history : has
  products ||--o{ inventory_balances : has
  invoices ||--o{ product_price_history : sources

  products {
    int id PK
    string product_name
    string normalized_name UK
    string hsn_code
    float latest_price
    datetime latest_invoice_date
    string supplier_name
    datetime created_at
    datetime updated_at
  }

  product_price_history {
    int id PK
    int product_id FK
    float unit_price
    float quantity
    int invoice_id FK
    datetime created_at
  }

  invoices {
    int id PK
    string file_path UK
    string filename
    string shipment_folder
    string supplier_name
    string invoice_number
    datetime invoice_date
    string currency
    string status
    text error_message
    int line_count
    datetime ingested_at
  }

  inventory_balances {
    int id PK
    int product_id FK
    string location
    float quantity_available
    string source_file
    datetime imported_at
    datetime updated_at
  }
```

---

## Table: `products`

Canonical product catalog. **One row per unique product.**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | **PK**, autoincrement | Internal product ID |
| `product_name` | VARCHAR(512) | NOT NULL | Display name (best/cleanest from invoices) |
| `normalized_name` | VARCHAR(512) | NOT NULL, **UNIQUE INDEX** | Deduplication key |
| `hsn_code` | VARCHAR(32) | INDEX, nullable | 8-digit HS code |
| `latest_price` | FLOAT | nullable | Most recent invoice unit price (USD) |
| `latest_invoice_date` | DATETIME(tz) | nullable | Date of invoice that set latest price |
| `supplier_name` | VARCHAR(256) | nullable | e.g. APEX CHEMICALS (S) PTE LTD |
| `created_at` | DATETIME(tz) | NOT NULL, default now | Row created |
| `updated_at` | DATETIME(tz) | NOT NULL, on update | Last modified |

**Unique index:** `ix_products_normalized_name_unique` on `normalized_name`

### How products are uniquely identified

Products are identified by **`normalized_name`**, computed by `normalize_product_name()`:

```
APEX-MOTC      → APEX MOTC
Apex Motc      → APEX MOTC
AFT-B201 ...   → AFT B201 STABILISER & SLUDGE CONDITIONER
```

Rules: uppercase, hyphen→space, OCR junk removal, collapsed whitespace.

**HSN is not part of the unique key** — same product keeps one row; HSN updated from newer invoices if missing.

---

## Table: `product_price_history`

Append-only price trail. **Never delete on re-ingest** (except dedup merge).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | **PK** | History row ID |
| `product_id` | INTEGER | **FK** → products.id CASCADE | Product |
| `unit_price` | FLOAT | NOT NULL | Unit price from invoice line (USD) |
| `quantity` | FLOAT | nullable | Qty from invoice line |
| `invoice_id` | INTEGER | **FK** → invoices.id SET NULL | Source invoice |
| `created_at` | DATETIME(tz) | NOT NULL, INDEX | Record timestamp |

---

## Table: `invoices`

One row per PDF file processed.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | **PK** | Invoice record ID |
| `file_path` | VARCHAR(1024) | **UNIQUE** | Absolute path to PDF |
| `filename` | VARCHAR(512) | NOT NULL | File basename |
| `shipment_folder` | VARCHAR(512) | nullable | Parent folder under INWARD SHIPMENTS |
| `supplier_name` | VARCHAR(256) | nullable | Parsed from header |
| `invoice_number` | VARCHAR(128) | INDEX | e.g. INV: 26012901-R2 |
| `invoice_date` | DATETIME(tz) | INDEX | Parsed invoice date |
| `currency` | VARCHAR(8) | default USD | Currency code |
| `status` | VARCHAR(32) | default completed | completed \| failed |
| `error_message` | TEXT | nullable | Parse failure reason |
| `line_count` | INTEGER | default 0 | Products extracted |
| `ingested_at` | DATETIME(tz) | NOT NULL | When ingested |

---

## Table: `inventory_balances`

**Future inventory import** — prepared but empty in current deployment.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | **PK** | Balance row ID |
| `product_id` | INTEGER | **FK** → products.id CASCADE | Product |
| `location` | VARCHAR(256) | NOT NULL, INDEX | Warehouse / city |
| `quantity_available` | FLOAT | NOT NULL, default 0 | Stock qty |
| `source_file` | VARCHAR(512) | nullable | Import file reference |
| `imported_at` | DATETIME(tz) | NOT NULL | First import time |
| `updated_at` | DATETIME(tz) | NOT NULL | Last update |

**Unique constraint:** `uq_inventory_product_location` on (`product_id`, `location`)

---

## Deduplication Strategy

1. **Prevention (ingestion):** `ProductService.upsert_from_invoice_line()` looks up by `normalized_name` only; never inserts duplicate.
2. **Correction (batch):** `backend/scripts/deduplicate_products.py`:
   - Drops legacy composite index if present
   - Groups products by `normalize_product_name(product_name)`
   - Keeps row with most price history + latest invoice
   - Reassigns `product_price_history` and `inventory_balances` FKs
   - Deletes duplicate product rows
   - Recreates unique index on `normalized_name`

Run after normalization rule changes:

```bash
cd backend && export PYTHONPATH=$(pwd) && python scripts/deduplicate_products.py
```

---

## Sample Queries

```sql
-- Search by normalized name
SELECT * FROM products WHERE normalized_name LIKE '%APEX 122%';

-- Price history for product
SELECT ph.unit_price, ph.quantity, i.filename, i.invoice_date
FROM product_price_history ph
LEFT JOIN invoices i ON ph.invoice_id = i.id
WHERE ph.product_id = 1
ORDER BY ph.created_at DESC;
```
