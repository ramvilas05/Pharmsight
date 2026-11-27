from uuid import UUID

from sqlalchemy.orm import Session

from app.db.repositories.sales import SalesRepository
from app.domain.models.sales_record import SalesRecord


class AnalyticsValidationError(ValueError):
    pass


class AnalyticsAllowlists:
    def __init__(self, session: Session, tenant_id: UUID) -> None:
        repo = SalesRepository(session)
        self.products = repo.distinct_values(tenant_id, SalesRecord.product)
        self.geographies = repo.distinct_values(tenant_id, SalesRecord.geography)
        self.therapeutic_areas = repo.distinct_values(
            tenant_id,
            SalesRecord.therapeutic_area,
        )
        self.periods = repo.distinct_values(tenant_id, SalesRecord.reporting_month)

    def require_product(self, product: str | None) -> str | None:
        if product is None:
            return None
        if product not in self.products:
            raise AnalyticsValidationError(f"Unknown product: {product}")
        return product

    def require_geography(self, geography: str | None) -> str | None:
        if geography is None:
            return None
        if geography not in self.geographies:
            raise AnalyticsValidationError(f"Unknown geography: {geography}")
        return geography

    def require_area(self, area: str | None) -> str | None:
        if area is None:
            return None
        if area not in self.therapeutic_areas:
            raise AnalyticsValidationError(f"Unknown therapeutic area: {area}")
        return area

    def require_period(self, period: str | None) -> str | None:
        if period is None:
            return None
        if period not in self.periods:
            raise AnalyticsValidationError(f"Unknown reporting month: {period}")
        return period

    def require_limit(self, limit: int | None, default: int = 3) -> int:
        value = default if limit is None else limit
        if value < 1 or value > 20:
            raise AnalyticsValidationError("limit must be between 1 and 20")
        return value
