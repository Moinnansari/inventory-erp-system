# Deployment Guide

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | 18+ | Frontend |
| Python | 3.11+ | Backend |
| Tesseract | latest | OCR |
| Poppler | latest | pdf2image |
| Git | — | Clone repo |

---

## Local Development Setup

### 1. Clone repository

```bash
git clone https://github.com/Moinnansari/inventory-erp-system.git
cd inventory-erp-system
```

### 2. Add invoice PDFs

Place commercial/scanned invoices under:

```
INWARD SHIPMENTS/
├── Apex First Shipment/
│   └── invoice.pdf
└── Commercial Invoice INDIA 2 - rev.pdf
```

> **Note:** `INWARD SHIPMENTS/` is gitignored (business data). Copy PDFs manually on each machine.

### 3. Backend setup

```bash
cd backend

# macOS OCR dependencies
brew install tesseract poppler

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env  # or edit .env directly
```

**`backend/.env`:**
```env
DATABASE_URL=sqlite:///data/inventory.db
INVOICES_ROOT=../INWARD SHIPMENTS
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
OCR_DPI=200
```

### 4. Ingest invoices & deduplicate

```bash
export PYTHONPATH=$(pwd)
python scripts/ingest_invoices.py
python scripts/deduplicate_products.py
```

### 5. Start backend

```bash
./scripts/run_dev.sh
# or
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Verify: http://localhost:8000/docs

### 6. Frontend setup

```bash
cd ..   # project root
npm install

# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

npm run dev
```

Verify: http://localhost:3000/products

---

## Environment Variables

### Frontend (`.env.local`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | Yes | — | Backend base URL |

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | No | sqlite path | SQLAlchemy connection |
| `INVOICES_ROOT` | No | ../INWARD SHIPMENTS | PDF scan root |
| `API_HOST` | No | 0.0.0.0 | Bind host |
| `API_PORT` | No | 8000 | Bind port |
| `LOG_LEVEL` | No | INFO | Logging level |
| `CORS_ORIGINS` | No | localhost:3000 | Comma-separated origins |
| `POPPLER_PATH` | No | auto | Poppler bin directory |
| `TESSERACT_CMD` | No | PATH | Tesseract binary |
| `OCR_DPI` | No | 200 | OCR render DPI |

---

## Production Deployment Strategy

### Recommended architecture

```
                    ┌─────────────┐
   Users ──────────►│   Nginx     │
                    │  (reverse   │
                    │   proxy)    │
                    └──────┬──────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
     ┌─────────────────┐      ┌─────────────────┐
     │  Next.js :3000  │      │ FastAPI :8000   │
     │  (npm start)    │      │ (gunicorn/      │
     │                 │      │  uvicorn workers)│
     └─────────────────┘      └────────┬────────┘
                                       ▼
                              ┌─────────────────┐
                              │  PostgreSQL     │
                              │  (not SQLite)   │
                              └─────────────────┘
                                       ▲
                              ┌────────┴────────┐
                              │  PDF Storage    │
                              │  (S3 / NFS)     │
                              └─────────────────┘
```

### Production checklist

- [ ] Migrate SQLite → **PostgreSQL** (update `DATABASE_URL`)
- [ ] Add **Alembic** migrations (replace `create_all`)
- [ ] Run backend with **gunicorn + uvicorn workers**
- [ ] Build frontend: `npm run build && npm start`
- [ ] Set `NEXT_PUBLIC_API_URL` to production API URL
- [ ] Configure Nginx SSL (Let's Encrypt)
- [ ] Store invoice PDFs on persistent volume (not in repo)
- [ ] Add API authentication (JWT / API keys)
- [ ] Set up scheduled ingestion (cron or Celery beat)
- [ ] Enable structured logging + monitoring (Sentry, Datadog)
- [ ] Backup database daily

### Docker (future)

Not yet containerized. Suggested services:

- `frontend` — Node alpine, multi-stage build
- `backend` — Python slim + tesseract + poppler
- `postgres` — database
- `nginx` — reverse proxy

### CI/CD (future)

GitHub Actions workflow:

1. Lint frontend + backend
2. Run normalization unit tests
3. Build Docker images
4. Deploy to staging/production

---

## Maintenance Commands

```bash
# Re-ingest after new PDFs
curl -X POST http://localhost:8000/ingest

# Deduplicate after normalization changes
cd backend && python scripts/deduplicate_products.py

# Refresh project documentation
python scripts/update_project_memory.py
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Frontend shows "API unavailable" | Start backend on port 8000 |
| OCR fails with poppler error | `brew install poppler`, set POPPLER_PATH |
| OCR fails with tesseract error | `brew install tesseract` |
| Duplicate products | Run `deduplicate_products.py` |
| Empty search results | Run ingest; check INWARD SHIPMENTS path in .env |
| CORS errors | Add frontend origin to CORS_ORIGINS |
