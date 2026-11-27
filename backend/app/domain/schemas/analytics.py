from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class AnalyticsEvidence(BaseModel):
    operation: str
    metric_definition: str
    formula: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    tenant_scoped: bool = True


class AnalyticsResult(BaseModel):
    answer: str
    evidence: AnalyticsEvidence


class DecimalEncoderMixin(BaseModel):
    @staticmethod
    def encode_decimal(value: Decimal) -> str:
        return format(value, "f")
