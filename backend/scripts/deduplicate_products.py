#!/usr/bin/env python3
"""
Merge duplicate products by normalized_name.

Preserves price history and invoice references. Safe to run multiple times.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import text

from app.core.logging import setup_logging
from app.database.session import SessionLocal, engine, init_db
from app.models.inventory import InventoryBalance
from app.models.product import Product, ProductPriceHistory
from app.utils.normalize import normalize_product_name


def _drop_legacy_indexes(conn) -> None:
    conn.execute(text("DROP INDEX IF EXISTS ix_products_normalized_hsn"))
    conn.execute(text("DROP INDEX IF EXISTS ix_products_normalized_name_unique"))
    conn.commit()


def _pick_keeper(db, products: list[Product]) -> Product:
    def score(p: Product) -> tuple:
        history_count = (
            db.query(ProductPriceHistory).filter(ProductPriceHistory.product_id == p.id).count()
        )
        inv_ts = p.latest_invoice_date.timestamp() if p.latest_invoice_date else 0
        return (history_count, inv_ts, len(p.product_name))

    return max(products, key=score)


def deduplicate() -> None:
    setup_logging()
    init_db()

    with engine.connect() as conn:
        _drop_legacy_indexes(conn)

    db = SessionLocal()
    before_count = db.query(Product).count()

    # Group by freshly computed normalized key (do not bulk-update before merge)
    groups: dict[str, list[Product]] = defaultdict(list)
    for p in db.query(Product).all():
        key = normalize_product_name(p.product_name)
        if not key:
            key = f"__legacy_{p.id}"
        groups[key].append(p)

    merged = 0
    for normalized, group in groups.items():
        if len(group) < 2:
            if len(group) == 1:
                group[0].normalized_name = normalized
            continue

        keeper = _pick_keeper(db, group)
        keeper.normalized_name = normalized
        duplicates = [p for p in group if p.id != keeper.id]

        for dup in duplicates:
            db.query(ProductPriceHistory).filter(
                ProductPriceHistory.product_id == dup.id
            ).update({ProductPriceHistory.product_id: keeper.id}, synchronize_session=False)

            db.query(InventoryBalance).filter(
                InventoryBalance.product_id == dup.id
            ).update({InventoryBalance.product_id: keeper.id}, synchronize_session=False)

            db.delete(dup)
            merged += 1

        longest = max(group, key=lambda p: len(p.product_name))
        keeper.product_name = longest.product_name
        for p in group:
            if p.hsn_code and not keeper.hsn_code:
                keeper.hsn_code = p.hsn_code
        dated = [p for p in group if p.latest_invoice_date]
        if dated:
            best = max(dated, key=lambda p: p.latest_invoice_date or p.created_at)
            if keeper.latest_invoice_date is None or (
                best.latest_invoice_date
                and best.latest_invoice_date >= (keeper.latest_invoice_date or best.latest_invoice_date)
            ):
                keeper.latest_price = best.latest_price
                keeper.latest_invoice_date = best.latest_invoice_date

    # Fix singleton normalized names
    for p in db.query(Product).all():
        p.normalized_name = normalize_product_name(p.product_name) or p.normalized_name

    db.commit()
    after_count = db.query(Product).count()
    db.close()

    with engine.connect() as conn:
        conn.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS "
                "ix_products_normalized_name_unique ON products (normalized_name)"
            )
        )
        conn.commit()

    print("Product deduplication complete")
    print(f"  Products before: {before_count}")
    print(f"  Products after:  {after_count}")
    print(f"  Duplicates merged: {merged}")
    print("  Unique index on normalized_name applied.")


if __name__ == "__main__":
    deduplicate()
