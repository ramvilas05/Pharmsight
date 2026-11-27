from decimal import Decimal
from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.domain.models.sales_record import SalesRecord


class SalesRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def count_for_tenant(self, tenant_id: UUID) -> int:
        return int(
            self.session.scalar(
                select(func.count())
                .select_from(SalesRecord)
                .where(SalesRecord.tenant_id == tenant_id)
            )
            or 0
        )

    def distinct_values(self, tenant_id: UUID, column) -> set[str]:
        rows = self.session.scalars(
            select(column).where(SalesRecord.tenant_id == tenant_id).distinct()
        )
        return {str(value) for value in rows}

    def product_revenue_by_month(
        self,
        tenant_id: UUID,
        product: str,
    ) -> list[tuple[str, Decimal]]:
        stmt = (
            select(
                SalesRecord.reporting_month,
                func.sum(SalesRecord.revenue),
            )
            .where(
                SalesRecord.tenant_id == tenant_id,
                SalesRecord.product == product,
            )
            .group_by(SalesRecord.reporting_month)
            .order_by(SalesRecord.reporting_month)
        )
        return [(month, Decimal(total)) for month, total in self.session.execute(stmt)]

    def product_growth(
        self,
        tenant_id: UUID,
        *,
        limit: int,
    ) -> list[dict]:
        products = self.session.scalars(
            select(SalesRecord.product)
            .where(SalesRecord.tenant_id == tenant_id)
            .distinct()
        ).all()
        rows = []
        for product in products:
            series = self.product_revenue_by_month(tenant_id, product)
            if len(series) < 2:
                continue
            start_month, start_revenue = series[0]
            end_month, end_revenue = series[-1]
            if start_revenue == 0:
                continue
            growth = ((end_revenue - start_revenue) / start_revenue) * Decimal(100)
            rows.append(
                {
                    "product": product,
                    "start_month": start_month,
                    "end_month": end_month,
                    "start_revenue": start_revenue,
                    "end_revenue": end_revenue,
                    "growth_pct": growth,
                }
            )
        rows.sort(key=lambda row: row["growth_pct"], reverse=True)
        return rows[:limit]

    def underperforming_geographies(
        self,
        tenant_id: UUID,
        *,
        product: str | None,
        period: str | None,
        limit: int,
    ) -> list[dict]:
        stmt: Select = (
            select(
                SalesRecord.geography,
                SalesRecord.product,
                SalesRecord.reporting_month,
                func.sum(SalesRecord.units).label("units"),
                func.sum(SalesRecord.target_units).label("target_units"),
            )
            .where(SalesRecord.tenant_id == tenant_id)
            .group_by(
                SalesRecord.geography,
                SalesRecord.product,
                SalesRecord.reporting_month,
            )
        )
        if product:
            stmt = stmt.where(SalesRecord.product == product)
        if period:
            stmt = stmt.where(SalesRecord.reporting_month == period)

        rows = []
        for geography, prod, month, units, target in self.session.execute(stmt):
            variance = int(units) - int(target)
            if variance < 0:
                rows.append(
                    {
                        "geography": geography,
                        "product": prod,
                        "reporting_month": month,
                        "units": int(units),
                        "target_units": int(target),
                        "variance": variance,
                    }
                )
        rows.sort(key=lambda row: row["variance"])
        return rows[:limit]

    def top_market_share(
        self,
        tenant_id: UUID,
        *,
        geography: str | None,
        therapeutic_area: str | None,
        period: str | None,
        limit: int,
    ) -> list[dict]:
        stmt = select(
            SalesRecord.product,
            SalesRecord.geography,
            SalesRecord.therapeutic_area,
            SalesRecord.reporting_month,
            SalesRecord.market_share,
        ).where(SalesRecord.tenant_id == tenant_id)
        if geography:
            stmt = stmt.where(SalesRecord.geography == geography)
        if therapeutic_area:
            stmt = stmt.where(SalesRecord.therapeutic_area == therapeutic_area)
        if period:
            stmt = stmt.where(SalesRecord.reporting_month == period)
        stmt = stmt.order_by(SalesRecord.market_share.desc()).limit(limit)
        return [
            {
                "product": product,
                "geography": geo,
                "therapeutic_area": area,
                "reporting_month": month,
                "market_share": share,
            }
            for product, geo, area, month, share in self.session.execute(stmt)
        ]

    def therapeutic_area_comparison(
        self,
        tenant_id: UUID,
        *,
        therapeutic_areas: list[str] | None,
        period: str | None,
    ) -> list[dict]:
        stmt = (
            select(
                SalesRecord.therapeutic_area,
                func.sum(SalesRecord.revenue),
                func.sum(SalesRecord.units),
            )
            .where(SalesRecord.tenant_id == tenant_id)
            .group_by(SalesRecord.therapeutic_area)
            .order_by(SalesRecord.therapeutic_area)
        )
        if therapeutic_areas:
            stmt = stmt.where(SalesRecord.therapeutic_area.in_(therapeutic_areas))
        if period:
            stmt = stmt.where(SalesRecord.reporting_month == period)
        return [
            {
                "therapeutic_area": area,
                "revenue": Decimal(revenue),
                "units": int(units),
            }
            for area, revenue, units in self.session.execute(stmt)
        ]
