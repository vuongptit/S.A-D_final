from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from app.config import get_settings


def create_db_engine() -> Engine:
    settings = get_settings()
    return create_engine(settings.database_url, pool_pre_ping=True)


engine = create_db_engine()


def check_database() -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def get_db_connection() -> Generator:
    with engine.connect() as connection:
        yield connection
