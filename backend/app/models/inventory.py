"""
Future inventory import support.

When warehouse stock files are imported, rows map to `products` via `normalized_name`
and quantities are stored per location here without changing the product schema.
"""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class InventoryBalance(Base):
    __tablename__ = "inventory_balances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    location: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    quantity_available: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    source_file: Mapped[str | None] = mapped_column(String(512))
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    product: Mapped["Product"] = relationship(
        "Product", back_populates="inventory_balances"
    )

    __table_args__ = (
        UniqueConstraint("product_id", "location", name="uq_inventory_product_location"),
    )
