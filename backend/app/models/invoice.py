from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    file_path: Mapped[str] = mapped_column(String(1024), unique=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    shipment_folder: Mapped[str | None] = mapped_column(String(512))
    supplier_name: Mapped[str | None] = mapped_column(String(256))
    invoice_number: Mapped[str | None] = mapped_column(String(128), index=True)
    invoice_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    currency: Mapped[str | None] = mapped_column(String(8), default="USD")
    status: Mapped[str] = mapped_column(String(32), default="completed")  # completed | failed | skipped
    error_message: Mapped[str | None] = mapped_column(Text)
    line_count: Mapped[int] = mapped_column(Integer, default=0)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    line_items: Mapped[list["ProductPriceHistory"]] = relationship(
        "ProductPriceHistory",
        back_populates="invoice",
    )
