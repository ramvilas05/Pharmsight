from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies.database import get_db

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ready",
        "service": "pharmsight",
    }


@router.get("/ready")
def ready(session: Session = Depends(get_db)) -> dict[str, str]:
    try:
        session.execute(text("SELECT 1"))
        session.execute(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        )
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Database or pgvector is not ready",
        ) from error
    return {
        "status": "ready",
        "database": "ready",
        "pgvector": "ready",
    }
