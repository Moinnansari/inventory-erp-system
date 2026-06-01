from datetime import datetime

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.product import Product, ProductPriceHistory
from app.utils.normalize import clean_ocr_product_name, normalize_hsn, normalize_product_name


class ProductRepository:
    def get_by_normalized(self, db: Session, normalized_name: str) -> Product | None:
        return (
            db.query(Product)
            .filter(Product.normalized_name == normalized_name)
            .first()
        )

    def search(self, db: Session, q: str, limit: int = 50) -> list[Product]:
        term = q.strip()
        if not term:
            return (
                db.query(Product)
                .order_by(Product.latest_invoice_date.desc().nullslast())
                .limit(limit)
                .all()
            )

        normalized = normalize_product_name(term)
        like = f"%{term}%"
        norm_like = f"%{normalized}%"

        return (
            db.query(Product)
            .filter(
                or_(
                    Product.product_name.ilike(like),
                    Product.normalized_name.ilike(norm_like),
                    Product.hsn_code.ilike(like),
                    Product.supplier_name.ilike(like),
                )
            )
            .order_by(Product.latest_invoice_date.desc().nullslast())
            .limit(limit)
            .all()
        )

    def get_with_history(self, db: Session, product_id: int) -> Product | None:
        return (
            db.query(Product)
            .options(
                joinedload(Product.price_history).joinedload(ProductPriceHistory.invoice),
                joinedload(Product.inventory_balances),
            )
            .filter(Product.id == product_id)
            .first()
        )


class ProductService:
    def __init__(self) -> None:
        self.repo = ProductRepository()

    def upsert_from_invoice_line(
        self,
        db: Session,
        *,
        product_name: str,
        hsn_code: str | None,
        unit_price: float,
        quantity: float | None,
        supplier_name: str | None,
        invoice_date: datetime | None,
        invoice_id: int,
    ) -> Product:
        cleaned_name = clean_ocr_product_name(product_name)
        normalized = normalize_product_name(cleaned_name or product_name)
        hsn = normalize_hsn(hsn_code)

        product = self.repo.get_by_normalized(db, normalized)
        display_name = cleaned_name or product_name.strip()

        if not product:
            product = Product(
                product_name=display_name,
                normalized_name=normalized,
                hsn_code=hsn,
                latest_price=unit_price,
                latest_invoice_date=invoice_date,
                supplier_name=supplier_name,
            )
            db.add(product)
            db.flush()
        else:
            # Prefer longer, cleaner display name
            if len(display_name) > len(product.product_name):
                product.product_name = display_name

            if hsn and (not product.hsn_code or self._is_newer(invoice_date, product.latest_invoice_date)):
                product.hsn_code = hsn

            if supplier_name:
                product.supplier_name = supplier_name

            if self._is_newer(invoice_date, product.latest_invoice_date):
                product.latest_price = unit_price
                product.latest_invoice_date = invoice_date

        history = ProductPriceHistory(
            product_id=product.id,
            unit_price=unit_price,
            quantity=quantity,
            invoice_id=invoice_id,
        )
        db.add(history)
        return product

    @staticmethod
    def _is_newer(
        candidate: datetime | None, current: datetime | None
    ) -> bool:
        if candidate is None:
            return current is None
        if current is None:
            return True
        return candidate >= current
