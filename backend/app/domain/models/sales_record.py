from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SalesRecord(Base):
    __tablename__ = "sales_records"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey("tenants.id"),
        nullable=False,
        index=True,
    )
    product: Mapped[str] = mapped_column(String(100), index=True)
    therapeutic_area: Mapped[str] = mapped_column(String(100), index=True)
    geography: Mapped[str] = mapped_column(String(100), index=True)
    reporting_month: Mapped[str] = mapped_column(String(7), index=True)
    target_units: Mapped[int] = mapped_column(Integer)
    units: Mapped[int] = mapped_column(Integer)
    revenue: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    market_share: Mapped[Decimal] = mapped_column(Numeric(7, 4))
    competitor: Mapped[str] = mapped_column(String(100))
