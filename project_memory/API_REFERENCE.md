# API Reference

Base URL (development): `http://localhost:8000`  
Interactive docs: `http://localhost:8000/docs`  
OpenAPI JSON: `http://localhost:8000/openapi.json`

All JSON endpoints return `application/json` unless noted.

---

## Health

### `GET /health`

**Response:**
```json
{ "status": "ok" }
```

---

## Products

### `GET /products/search`

Instant product search for ERP dashboard.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `q` | string | `""` | Search term (name, normalized name, HSN, supplier) |
| `limit` | int | 50 | Max results (1–200) |

**Example:**
```bash
curl "http://localhost:8000/products/search?q=apex+122&limit=20"
```

**Response:**
```json
{
  "query": "apex 122",
  "count": 1,
  "results": [
    {
      "id": 1,
      "product_name": "APEX-122 METAL BRIGHTENER",
      "normalized_name": "APEX 122 METAL BRIGHTENER",
      "hsn_code": "34029019",
      "latest_price": 3.09,
      "latest_invoice_date": "2024-07-15T00:00:00",
      "supplier_name": "APEX CHEMICALS (S) PTE LTD"
    }
  ]
}
```

**Frontend usage:** `src/services/products.ts` → `searchProducts()` → React Query on `/products` page.

---

### `GET /products/{product_id}`

Full product detail with price and invoice history.

**Example:**
```bash
curl "http://localhost:8000/products/1"
```

**Response:**
```json
{
  "id": 1,
  "product_name": "APEX-122 METAL BRIGHTENER",
  "normalized_name": "APEX 122 METAL BRIGHTENER",
  "hsn_code": "34029019",
  "latest_price": 3.09,
  "latest_invoice_date": "2024-07-15T00:00:00",
  "supplier_name": "APEX CHEMICALS (S) PTE LTD",
  "created_at": "2026-05-20T08:31:00",
  "updated_at": "2026-05-20T08:31:00",
  "price_history": [
    {
      "id": 10,
      "unit_price": 3.09,
      "quantity": 800.0,
      "created_at": "2026-05-20T08:31:00",
      "invoice_id": 3,
      "invoice_number": "24071501",
      "invoice_filename": "Commercial Invoice INDIA 2 - rev.pdf",
      "shipment_folder": null
    }
  ],
  "inventory_balances": []
}
```

**Frontend usage:** `getProductDetails(id)` → `/products/[id]` page.

**Errors:** `404` if product not found or merged during deduplication.

---

### `GET /products/export/csv`

Download products as CSV.

| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | string | Optional search filter |

**Example:**
```bash
curl -o products.csv "http://localhost:8000/products/export/csv?q=apex"
```

**Response:** `text/csv` file download.

---

### `GET /products/export/excel`

Download products as Excel (.xlsx).

**Example:**
```bash
curl -o products.xlsx "http://localhost:8000/products/export/excel"
```

**Response:** `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

> **Note:** Route order matters — export routes are registered before `/{product_id}`.

---

## Invoices

### `GET /invoices`

List all ingested invoice PDF records.

**Example:**
```bash
curl "http://localhost:8000/invoices"
```

**Response:**
```json
{
  "count": 5,
  "results": [
    {
      "id": 1,
      "filename": "CIPL (BE. 1001289).pdf",
      "file_path": "/path/to/INWARD SHIPMENTS/CIPL (BE. 1001289).pdf",
      "shipment_folder": null,
      "supplier_name": "APEX CHEMICALS (S) PTE LTD",
      "invoice_number": null,
      "invoice_date": "2024-04-12T00:00:00",
      "status": "completed",
      "line_count": 4,
      "error_message": null,
      "ingested_at": "2026-05-20T08:31:00"
    }
  ]
}
```

---

## Ingestion

### `POST /ingest`

Re-scan all PDFs under `INWARD SHIPMENTS/` and upsert database.

**Example:**
```bash
curl -X POST "http://localhost:8000/ingest"
```

**Response:**
```json
{
  "scanned": 5,
  "ingested": 5,
  "skipped": 0,
  "failed": 0,
  "products_touched": 47,
  "errors": []
}
```

**When to use:** After adding new PDFs to `INWARD SHIPMENTS/`.

---

## CORS

Allowed origins (from `backend/.env`):

```
http://localhost:3000
http://127.0.0.1:3000
```

---

## Frontend Environment

```env
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Client: `src/lib/api-client.ts` — prepends base URL to all paths.

---

## Auto-generated endpoint list

<!-- auto:api-endpoints -->
| Method | Path | Router file |
|--------|------|-------------|
| GET | /health | main.py |
| GET | /products/search | api/products.py |
| GET | /products/export/csv | api/products.py |
| GET | /products/export/excel | api/products.py |
| GET | /products/{product_id} | api/products.py |
| GET | /invoices | api/invoices.py |
| POST | /ingest | api/ingest.py |
<!-- /auto:api-endpoints -->
