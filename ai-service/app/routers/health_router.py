from fastapi import APIRouter

from app.config import get_settings
from app.db import check_database

router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": get_settings().service_name}


@router.get("/health/db")
def database_health_check() -> dict[str, str]:
    check_database()
    return {"status": "ok", "database": "postgresql"}
