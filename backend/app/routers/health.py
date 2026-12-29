import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import engine


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get("/health", response_model=None)
def health_check() -> dict[str, bool | str] | JSONResponse:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("MySQL health check failed")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database_connected": False},
        )

    return {"status": "ok", "database_connected": True}
