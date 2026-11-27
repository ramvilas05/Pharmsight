import re
from decimal import Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.repositories.sales import SalesRepository
from app.domain.schemas.analytics import AnalyticsEvidence, AnalyticsResult
from app.services.analytics.parameter_validation import (
    AnalyticsAllowlists,
    AnalyticsValidationError,
)


def _serialize_rows(rows: list[dict]) -> list[dict]:
    serialized = []
    for row in rows:
        item = {}
        for key, value in row.items():
            if isinstance(value, Decimal):
                item[key] = format(value, "f")
            else:
                item[key] = value
        serialized.append(item)
    return serialized


class AnalyticsService:
    OPERATIONS = {
        "highest_growth",
        "underperforming_geographies",
        "month_on_month_revenue",
        "top_market_share",
        "therapeutic_area_comparison",
    }

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repo = SalesRepository(session)

    def run(
        self,
        *,
        tenant_id: UUID,
        operation: str,
        params: dict | None = None,
    ) -> AnalyticsResult:
        params = params or {}
        if operation not in self.OPERATIONS:
            raise AnalyticsValidationError(f"Unsupported analytics operation: {operation}")
        allowlists = AnalyticsAllowlists(self.session, tenant_id)

        if operation == "highest_growth":
            return self._highest_growth(tenant_id, allowlists, params)
        if operation == "underperforming_geographies":
            return self._underperforming(tenant_id, allowlists, params)
        if operation == "month_on_month_revenue":
            return self._mom(tenant_id, allowlists, params)
        if operation == "top_market_share":
            return self._top_share(tenant_id, allowlists, params)
        return self._therapeutic(tenant_id, allowlists, params)

    def infer_and_run(self, *, tenant_id: UUID, question: str) -> AnalyticsResult:
        operation, params = infer_analytics_intent(question)
        return self.run(tenant_id=tenant_id, operation=operation, params=params)

    def _highest_growth(
        self,
        tenant_id: UUID,
        allowlists: AnalyticsAllowlists,
        params: dict,
    ) -> AnalyticsResult:
        limit = allowlists.require_limit(params.get("limit"), default=5)
        rows = self.repo.product_growth(tenant_id, limit=limit)
        evidence = AnalyticsEvidence(
            operation="highest_growth",
            metric_definition="Percent revenue growth from earliest to latest month",
            formula="(end_revenue - start_revenue) / start_revenue * 100",
            parameters={"limit": limit},
            rows=_serialize_rows(rows),
        )
        if not rows:
            answer = "No product growth data is available for this tenant."
        else:
            top = rows[0]
            growth = top["growth_pct"]
            growth_text = (
                "n/a"
                if growth is None
                else f"{format(growth, '.2f')}%"
            )
            answer = (
                f"{top['product']} has the highest sales growth at {growth_text} "
                f"from {top['start_month']} to {top['end_month']}."
            )
        return AnalyticsResult(answer=answer, evidence=evidence)

    def _underperforming(
        self,
        tenant_id: UUID,
        allowlists: AnalyticsAllowlists,
        params: dict,
    ) -> AnalyticsResult:
        product = allowlists.require_product(params.get("product"))
        period = allowlists.require_period(params.get("period"))
        limit = allowlists.require_limit(params.get("limit"), default=5)
        rows = self.repo.underperforming_geographies(
            tenant_id,
            product=product,
            period=period,
            limit=limit,
        )
        evidence = AnalyticsEvidence(
            operation="underperforming_geographies",
            metric_definition="Geographies where units sold are below target_units",
            formula="variance = units - target_units",
            parameters={"product": product, "period": period, "limit": limit},
            rows=_serialize_rows(rows),
        )
        if not rows:
            answer = "No underperforming geographies were found for the requested scope."
        else:
            top = rows[0]
            answer = (
                f"{top['geography']} is underperforming for {top['product']} in "
                f"{top['reporting_month']} with variance {top['variance']} units."
            )
        return AnalyticsResult(answer=answer, evidence=evidence)

    def _mom(
        self,
        tenant_id: UUID,
        allowlists: AnalyticsAllowlists,
        params: dict,
    ) -> AnalyticsResult:
        product = params.get("product")
        if not product:
            raise AnalyticsValidationError("product is required for month-on-month revenue")
        product = allowlists.require_product(product)
        assert product is not None
        series = self.repo.product_revenue_by_month(tenant_id, product)
        rows = []
        previous = None
        for month, revenue in series:
            growth = None
            if previous is not None and previous != 0:
                growth = ((revenue - previous) / previous) * Decimal(100)
            rows.append(
                {
                    "product": product,
                    "reporting_month": month,
                    "revenue": revenue,
                    "mom_growth_pct": growth,
                }
            )
            previous = revenue
        evidence = AnalyticsEvidence(
            operation="month_on_month_revenue",
            metric_definition="Month-over-month revenue change for a product",
            formula="(month_revenue - previous_month_revenue) / previous_month_revenue * 100",
            parameters={"product": product},
            rows=_serialize_rows(rows),
        )
        if len(rows) < 2:
            answer = f"Insufficient monthly history for {product}."
        else:
            latest = rows[-1]
            growth = latest["mom_growth_pct"]
            growth_text = "n/a" if growth is None else f"{format(Decimal(growth), '.2f')}%"
            answer = (
                f"Month-on-month revenue growth for {product} in "
                f"{latest['reporting_month']} is {growth_text}."
            )
        return AnalyticsResult(answer=answer, evidence=evidence)

    def _top_share(
        self,
        tenant_id: UUID,
        allowlists: AnalyticsAllowlists,
        params: dict,
    ) -> AnalyticsResult:
        geography = allowlists.require_geography(params.get("geography"))
        area = allowlists.require_area(params.get("therapeutic_area"))
        period = allowlists.require_period(params.get("period"))
        limit = allowlists.require_limit(params.get("limit"), default=3)
        rows = self.repo.top_market_share(
            tenant_id,
            geography=geography,
            therapeutic_area=area,
            period=period,
            limit=limit,
        )
        evidence = AnalyticsEvidence(
            operation="top_market_share",
            metric_definition="Highest market_share rows for the selected filters",
            formula="order by market_share desc limit N",
            parameters={
                "geography": geography,
                "therapeutic_area": area,
                "period": period,
                "limit": limit,
            },
            rows=_serialize_rows(rows),
        )
        if not rows:
            answer = "No market share rows matched the requested filters."
        else:
            names = ", ".join(row["product"] for row in rows)
            answer = f"Top products by market share: {names}."
        return AnalyticsResult(answer=answer, evidence=evidence)

    def _therapeutic(
        self,
        tenant_id: UUID,
        allowlists: AnalyticsAllowlists,
        params: dict,
    ) -> AnalyticsResult:
        areas = params.get("therapeutic_areas")
        if areas:
            for area in areas:
                allowlists.require_area(area)
        period = allowlists.require_period(params.get("period"))
        rows = self.repo.therapeutic_area_comparison(
            tenant_id,
            therapeutic_areas=areas,
            period=period,
        )
        evidence = AnalyticsEvidence(
            operation="therapeutic_area_comparison",
            metric_definition="Aggregate revenue and units by therapeutic area",
            formula="sum(revenue), sum(units) group by therapeutic_area",
            parameters={"therapeutic_areas": areas, "period": period},
            rows=_serialize_rows(rows),
        )
        if not rows:
            answer = "No therapeutic area performance data is available."
        else:
            parts = [
                f"{row['therapeutic_area']}: revenue {row['revenue']}"
                for row in _serialize_rows(rows)
            ]
            answer = "Therapeutic area comparison — " + "; ".join(parts) + "."
        return AnalyticsResult(answer=answer, evidence=evidence)


def infer_analytics_intent(question: str) -> tuple[str, dict]:
    q = question.lower()
    params: dict = {}

    product_match = re.search(
        r"\b(cardivastin|neurozen|pulmax|immunova|product [a-d])\b",
        q,
        flags=re.IGNORECASE,
    )
    if product_match:
        params["product"] = product_match.group(1).title().replace("Product ", "Product ")
        # Normalize known catalog casing
        catalog = {
            "cardivastin": "Cardivastin",
            "neurozen": "Neurozen",
            "pulmax": "Pulmax",
            "immunova": "Immunova",
        }
        key = product_match.group(1).lower()
        if key in catalog:
            params["product"] = catalog[key]

    if "market share" in q:
        return "top_market_share", {**params, "limit": 3}
    if "month-on-month" in q or "month on month" in q or "mom" in q:
        if "product" not in params:
            params["product"] = "Cardivastin"
        return "month_on_month_revenue", params
    if "therapeutic" in q:
        return "therapeutic_area_comparison", params
    if "underperform" in q or "against" in q and "target" in q:
        return "underperforming_geographies", params
    if "growth" in q or "highest sales" in q:
        return "highest_growth", {"limit": 5}
    return "highest_growth", {"limit": 5}
