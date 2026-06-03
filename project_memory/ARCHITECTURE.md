# Architecture

## High-Level System Diagram

```mermaid
flowchart TB
  subgraph Input
    PDF[Invoice PDFs\nINWARD SHIPMENTS/]
  end

  subgraph Backend["Backend (FastAPI)"]
    SCAN[PDF Scanner]
    DETECT[Text Detection]
    PLUMBER[pdfplumber Parser]
    OCR[OCR Service\npdf2image + OpenCV + Tesseract]
    POST[OCR Post-process]
    PARSE[Line Item Parser]
    NORM[Normalization Engine]
    INGEST[Ingestion Service]
    DB[(SQLite)]
    API[REST API]
  end

  subgraph Frontend["Frontend (Next.js)"]
    RQ[React Query]
    UI[Product Search UI]
    DETAIL[Product Detail Page]
  end

  PDF --> SCAN --> DETECT
  DETECT -->|text PDF| PLUMBER
  DETECT -->|scanned PDF| OCR --> POST
  PLUMBER --> PARSE
  POST --> PARSE
  PARSE --> NORM --> INGEST --> DB
  DB --> API
  API --> RQ --> UI
  API --> RQ --> DETAIL
```

## Data Flow: PDF → Database → Frontend

```mermaid
sequenceDiagram
  participant PDF as Invoice PDF
  participant Ing as IngestionService
  participant Par as InvoiceParser
  participant OCR as OcrService
  participant DB as SQLite
  participant API as FastAPI
  participant FE as Next.js

  Ing->>PDF: rglob *.pdf
  Ing->>Par: parse_invoice_pdf(path)
  alt Has extractable text
    Par->>Par: pdfplumber tables + text lines
  else Scanned image PDF
    Par->>OCR: extract_text_from_pdf
    OCR->>OCR: preprocess + tesseract
    Par->>Par: OCR heuristic line parser
  end
  Par-->>Ing: ParsedInvoice + line_items
  Ing->>DB: upsert Product (normalized_name)
  Ing->>DB: insert ProductPriceHistory
  Ing->>DB: upsert Invoice record

  FE->>API: GET /products/search?q=apex
  API->>DB: SQLAlchemy query
  DB-->>API: Product rows
  API-->>FE: JSON response
  FE->>FE: TanStack Table render
```

## Frontend Architecture

| Layer | Technology | Location |
|-------|------------|----------|
| Framework | Next.js 16 App Router | `src/app/` |
| UI | Tailwind v4 + Radix/shadcn-style components | `src/components/ui/` |
| Features | Product search feature module | `src/features/products/` |
| Data fetching | TanStack React Query | `src/app/providers.tsx` |
| Client state | Zustand (recent searches) | `src/store/` |
| API client | fetch wrapper | `src/lib/api-client.ts` |
| Services | Product API mapping | `src/services/products.ts` |

Route groups:

- `(app)/` — authenticated-style shell with sidebar
- Public landing at `/`

## Backend Architecture

| Layer | Pattern | Location |
|-------|---------|----------|
| API | FastAPI routers | `backend/app/api/` |
| Services | Business logic | `backend/app/services/` |
| Repository | ProductRepository in product_service | `backend/app/services/product_service.py` |
| Models | SQLAlchemy ORM | `backend/app/models/` |
| Schemas | Pydantic response models | `backend/app/schemas/` |
| Parsers | PDF + text extraction | `backend/app/parsers/` |
| Utils | Normalization, OCR, scanning | `backend/app/utils/` |
| Config | pydantic-settings | `backend/app/core/config.py` |

Dependency injection: `get_db()` session per request via FastAPI `Depends`.

## OCR Architecture

```mermaid
flowchart LR
  A[PDF page] --> B{Text chars >= 40?}
  B -->|Yes| C[pdfplumber]
  B -->|No| D[pdf2image 200 DPI]
  D --> E[OpenCV preprocess]
  E --> F[Tesseract --psm 6]
  F --> G[clean_ocr_text_block]
  G --> H[merge_multiline_ocr_rows]
  H --> I[parse_line_items_from_text ocr_mode=true]
  C --> J[parse_line_items_from_text ocr_mode=false]
```

## Database Architecture

- **Engine:** SQLAlchemy 2.x
- **Database:** SQLite (`backend/data/inventory.db`)
- **Migrations:** None (schema via `init_db()` + `create_all`) — production should add Alembic

Tables: `products`, `product_price_history`, `invoices`, `inventory_balances`

## Deployment Topology (Target)

```mermaid
flowchart LR
  User --> Nginx
  Nginx --> NextJS[Next.js :3000]
  Nginx --> FastAPI[FastAPI :8000]
  FastAPI --> PG[(PostgreSQL)]
  FastAPI --> S3[Invoice PDF Storage]
```

Current dev: both services run locally; SQLite file on disk; PDFs in `INWARD SHIPMENTS/`.

## Auto-generated file inventory

<!-- auto:file-inventory -->
**Backend Python files:** 30  
**Frontend TS/TSX files:** 29  
**Database tables:** inventory_balances, invoices, product_price_history, products  
**Invoice folder:** `INWARD SHIPMENTS/` (5 PDFs)
<!-- /auto:file-inventory -->
