"""Health checks for load balancers and orchestrators."""

import structlog
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from .db import SessionDep

router = APIRouter(prefix="/health", tags=["health"])
log = structlog.get_logger(__name__)


@router.get("/live")
async def live() -> dict[str, str]:
    """The process is running. Restart it if this fails."""
    return {"status": "ok"}


@router.get("/ready")
async def ready(session: SessionDep) -> dict[str, str]:
    """The database is reachable. Stop sending traffic if this fails."""
    try:
        await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError) as error:
        log.warning("database_unavailable", error=type(error).__name__)
        raise HTTPException(503, "Database unavailable") from error
    return {"status": "ok"}
