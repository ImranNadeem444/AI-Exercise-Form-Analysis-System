from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


# SQLAlchemy Engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
)


# Session Factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Base Class for all Models
class Base(DeclarativeBase):
    pass


# Dependency for FastAPI
def get_db():
    """
    Database Dependency

    Creates a new database session for each request
    and automatically closes it afterwards.
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()