from fastapi import APIRouter

from app.api import ingest, invoices, products

api_router = APIRouter()
api_router.include_router(products.router)
api_router.include_router(invoices.router)
api_router.include_router(ingest.router)
