from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class TenantContext:
    user_id: UUID
    tenant_id: UUID
    tenant_slug: str
    username: str
    role: str
