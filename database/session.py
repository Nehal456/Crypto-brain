from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.config import DatabaseConfig


config = DatabaseConfig()


engine = create_engine(
    config.database_url,
    echo=config.echo,
    future=True,
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_session():
    """
    Create a new database session.

    Usage:

        with get_session() as session:
            ...
    """
    return SessionLocal()
