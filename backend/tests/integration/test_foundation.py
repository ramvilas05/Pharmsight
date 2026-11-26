import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError

from app.db.repositories.documents import DocumentRepository
from app.db.repositories.sales import SalesRepository
from app.db.seeds.seed_all import seed_all
from app.db.session import SessionLocal
from app.domain.models.document import Document
from app.domain.models.sales_record import SalesRecord
from app.domain.models.tenant import Tenant
from app.domain.models.user import User


@pytest.fixture
def db_session():
    try:
        session = SessionLocal()
        session.execute(select(func.count()).select_from(Tenant))
    except OperationalError:
        pytest.skip("PostgreSQL/pgvector integration database is not available")
    yield session
    session.close()


def test_seed_contains_isolated_foundation_data(db_session):
    tenants = db_session.scalars(select(Tenant).order_by(Tenant.slug)).all()
    assert [tenant.slug for tenant in tenants] == ["tenant-a", "tenant-b"]

    tenant_a = next(tenant for tenant in tenants if tenant.slug == "tenant-a")
    tenant_b = next(tenant for tenant in tenants if tenant.slug == "tenant-b")

    assert SalesRepository(db_session).count_for_tenant(tenant_a.id) >= 600
    assert SalesRepository(db_session).count_for_tenant(tenant_b.id) >= 600
    assert len(DocumentRepository(db_session).list_for_tenant(tenant_a.id)) >= 5
    assert len(DocumentRepository(db_session).list_for_tenant(tenant_b.id)) >= 5


def test_user_records_are_tenant_scoped(db_session):
    users = db_session.scalars(select(User)).all()
    assert len(users) == 4
    assert len({user.tenant_id for user in users}) == 2


def test_document_categories_cover_milestone_requirements(db_session):
    categories = set(
        db_session.scalars(select(Document.category).distinct())
    )
    assert {
        "Market research",
        "Competitor intelligence",
        "Product performance",
        "Industry updates",
        "Commercial strategy",
    }.issubset(categories)


def test_sales_rows_have_required_fields(db_session):
    row = db_session.scalar(select(SalesRecord))
    assert row is not None
    assert row.product
    assert row.therapeutic_area
    assert row.geography
    assert len(row.reporting_month) == 7
    assert row.target_units >= 0
    assert row.units >= 0


def test_seed_is_idempotent(db_session):
    before = db_session.scalar(select(func.count()).select_from(SalesRecord))
    summary = seed_all()
    db_session.expire_all()
    after = db_session.scalar(select(func.count()).select_from(SalesRecord))

    assert summary["sales_records"] >= 0
    assert after == before
