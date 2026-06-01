from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.database.session import SessionLocal, init_db
from app.services.ingestion_service import IngestionService


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    init_db()

    settings = get_settings()
    # Auto-ingest invoices on startup when DB is empty
    db = SessionLocal()
    try:
        from app.models.product import Product

        count = db.query(Product).count()
        if count == 0 and settings.invoices_path.exists():
            IngestionService().ingest_all(db)
    finally:
        db.close()

    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Inventory ERP API",
        description="Invoice-driven product intelligence and inventory search backend",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(api_router)
    return app


app = create_app()
