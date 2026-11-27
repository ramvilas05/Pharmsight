import hashlib
from decimal import Decimal
from uuid import UUID, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.passwords import hash_password
from app.core.config import get_settings
from app.db.seeds.document_bodies import DOCUMENT_BODIES
from app.db.session import SessionLocal
from app.domain.models.document import Document, DocumentStatus
from app.domain.models.role import Role, RoleName
from app.domain.models.sales_record import SalesRecord
from app.domain.models.tenant import Tenant
from app.domain.models.user import User
from app.services.document_ingestion.ingestion_service import IngestionService
from app.services.providers.factory import get_embedding_provider

TENANT_A = UUID("10000000-0000-4000-8000-000000000001")
TENANT_B = UUID("10000000-0000-4000-8000-000000000002")

PRODUCTS = ("Cardivastin", "Neurozen", "Pulmax", "Immunova")
THERAPEUTIC_AREAS = ("Cardiology", "Neurology", "Respiratory", "Immunology")
GEOGRAPHIES = ("North", "South", "East", "West")
COMPETITOR_NAMES = ("Competitor Alpha", "Competitor Beta", "Competitor Gamma")


def stable_uuid(namespace: str, value: str) -> UUID:
    return uuid5(uuid5(UUID(namespace), "pharmsight"), value)


def _seed_roles(session: Session) -> dict[str, Role]:
    roles: dict[str, Role] = {}
    for role_name in (RoleName.ADMIN, RoleName.BUSINESS_USER):
        role = session.scalar(select(Role).where(Role.name == role_name.value))
        if role is None:
            role = Role(name=role_name.value)
            session.add(role)
            session.flush()
        roles[role_name.value] = role
    return roles


def _seed_tenant(
    session: Session,
    *,
    tenant_id: UUID,
    slug: str,
    name: str,
) -> Tenant:
    tenant = session.get(Tenant, tenant_id)
    if tenant is None:
        tenant = Tenant(id=tenant_id, slug=slug, name=name, active=True)
        session.add(tenant)
        session.flush()
    return tenant


def _seed_users(
    session: Session,
    roles: dict[str, Role],
) -> int:
    settings = get_settings()
    identities = (
        (
            TENANT_A,
            "tenant-a-admin",
            RoleName.ADMIN.value,
            settings.demo_password_tenant_a_admin.get_secret_value(),
        ),
        (
            TENANT_A,
            "tenant-a-user",
            RoleName.BUSINESS_USER.value,
            settings.demo_password_tenant_a_user.get_secret_value(),
        ),
        (
            TENANT_B,
            "tenant-b-admin",
            RoleName.ADMIN.value,
            settings.demo_password_tenant_b_admin.get_secret_value(),
        ),
        (
            TENANT_B,
            "tenant-b-user",
            RoleName.BUSINESS_USER.value,
            settings.demo_password_tenant_b_user.get_secret_value(),
        ),
    )

    count = 0
    for tenant_id, username, role_name, password in identities:
        user = session.scalar(
            select(User).where(
                User.tenant_id == tenant_id,
                User.username == username,
            )
        )
        if user is None:
            user = User(
                id=stable_uuid(str(tenant_id), username),
                tenant_id=tenant_id,
                role_id=roles[role_name].id,
                username=username,
                password_hash=hash_password(password),
                active=True,
            )
            session.add(user)
            count += 1
    return count


def _seed_documents(session: Session) -> int:
    categories = (
        ("Market research", "market-research"),
        ("Competitor intelligence", "competitor-intelligence"),
        ("Product performance", "product-performance"),
        ("Industry updates", "industry-updates"),
        ("Commercial strategy", "commercial-strategy"),
    )
    count = 0
    embedding_provider = get_embedding_provider()
    ingestion = IngestionService(session, embedding_provider=embedding_provider)

    for tenant_id in (TENANT_A, TENANT_B):
        for category, slug in categories:
            filename = f"{slug}-{str(tenant_id)[-3:]}.md"
            base = DOCUMENT_BODIES[slug]
            # Tenant B gets a distinct closing line so content hashes differ.
            content = (
                f"{base}\n\nTenant scope marker: {str(tenant_id)}\n"
                if tenant_id == TENANT_B
                else f"{base}\n"
            )
            if tenant_id == TENANT_B:
                content += (
                    "\nTenant B confidential note: do not share outside tenant B.\n"
                )

            content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
            existing = session.scalar(
                select(Document).where(
                    Document.tenant_id == tenant_id,
                    Document.content_hash == content_hash,
                )
            )
            if existing is None:
                # Migrate any prior short placeholder with same filename.
                prior = session.scalar(
                    select(Document).where(
                        Document.tenant_id == tenant_id,
                        Document.filename == filename,
                    )
                )
                if prior is not None:
                    prior.title = f"{category} - {slug}"
                    prior.mime_type = "text/markdown"
                    prior.category = category
                    prior.content_hash = content_hash
                    prior.raw_text = content
                    prior.status = DocumentStatus.QUEUED
                    session.flush()
                    ingestion.process_document(prior.id, tenant_id=tenant_id)
                    count += 1
                    continue

                document = Document(
                    id=stable_uuid(str(tenant_id), filename),
                    tenant_id=tenant_id,
                    title=f"{category} - {slug}",
                    filename=filename,
                    mime_type="text/markdown",
                    category=category,
                    content_hash=content_hash,
                    raw_text=content,
                    status=DocumentStatus.QUEUED,
                )
                session.add(document)
                session.flush()
                ingestion.process_document(document.id, tenant_id=tenant_id)
                count += 1
            elif existing.status != DocumentStatus.COMPLETED or not existing.raw_text:
                existing.raw_text = content
                ingestion.process_document(existing.id, tenant_id=tenant_id)
    return count


def _seed_sales(session: Session) -> int:
    count = 0
    for tenant_index, tenant_id in enumerate((TENANT_A, TENANT_B)):
        for index in range(600):
            product_index = (index + tenant_index) % len(PRODUCTS)
            area_index = (index * 3 + tenant_index) % len(THERAPEUTIC_AREAS)
            geography_index = (index * 5 + tenant_index) % len(GEOGRAPHIES)
            month_index = index % 12
            month = f"2025-{month_index + 1:02d}"

            units = 800 + ((index * 37 + tenant_index * 251) % 5000)
            target_units = 900 + ((index * 29 + tenant_index * 173) % 4700)
            # Force some North underperformance for demo queries.
            if GEOGRAPHIES[geography_index] == "North" and PRODUCTS[product_index] == "Cardivastin":
                units = max(100, target_units - 250 - (index % 40))

            revenue = Decimal(units * 125).quantize(Decimal("0.01"))
            market_share = Decimal(
                str(8.0 + ((index * 7 + tenant_index * 11) % 240) / 10)
            ).quantize(Decimal("0.0001"))
            competitor = COMPETITOR_NAMES[
                (index + tenant_index) % len(COMPETITOR_NAMES)
            ]

            record_id = stable_uuid(
                str(tenant_id),
                (
                    f"{index}-{PRODUCTS[product_index]}-"
                    f"{GEOGRAPHIES[geography_index]}-{month}"
                ),
            )
            existing = session.get(SalesRecord, record_id)
            if existing is None:
                session.add(
                    SalesRecord(
                        id=record_id,
                        tenant_id=tenant_id,
                        product=PRODUCTS[product_index],
                        therapeutic_area=THERAPEUTIC_AREAS[area_index],
                        geography=GEOGRAPHIES[geography_index],
                        reporting_month=month,
                        target_units=target_units,
                        units=units,
                        revenue=revenue,
                        market_share=market_share,
                        competitor=competitor,
                    )
                )
                count += 1
            elif (
                GEOGRAPHIES[geography_index] == "North"
                and PRODUCTS[product_index] == "Cardivastin"
                and existing.units >= existing.target_units
            ):
                existing.units = units
                existing.revenue = revenue
    return count


def seed_all() -> dict[str, int]:
    with SessionLocal() as session:
        roles = _seed_roles(session)
        _seed_tenant(
            session,
            tenant_id=TENANT_A,
            slug="tenant-a",
            name="Tenant A",
        )
        _seed_tenant(
            session,
            tenant_id=TENANT_B,
            slug="tenant-b",
            name="Tenant B",
        )
        _seed_users(session, roles)
        documents_added = _seed_documents(session)
        sales_added = _seed_sales(session)
        session.commit()

    return {
        "tenants": 2,
        "users": 4,
        "documents": documents_added,
        "sales_records": sales_added,
    }
