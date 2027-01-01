import os

DB_URL = os.getenv("DATABASE_URL", "sqlite:///./test_healthcare.db")
TEST_POSTGRES = DB_URL.startswith("postgresql")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core import database as dbmod
from app.core.rate_limit import rate_limiter
from app.models import Base
from app.main import app

engine_args = {}
if DB_URL.startswith("sqlite"):
    engine_args = {"connect_args": {"check_same_thread": False}}


@pytest.fixture(autouse=True)
def setup_db():
    rate_limiter._buckets.clear()
    if TEST_POSTGRES:
        # Assume migrations have been applied; truncate tables for test isolation
        with dbmod.engine.begin() as conn:
            tables = [t for t in Base.metadata.tables.keys() if t != "alembic_version"]
            if tables:
                conn.execute(text(f"TRUNCATE TABLE {', '.join(tables)} RESTART IDENTITY CASCADE"))
        yield
        # cleanup
        with dbmod.engine.begin() as conn:
            tables = [t for t in Base.metadata.tables.keys() if t != "alembic_version"]
            if tables:
                conn.execute(text(f"TRUNCATE TABLE {', '.join(tables)} RESTART IDENTITY CASCADE"))
    else:
        # SQLite: drop and recreate
        Base.metadata.drop_all(bind=dbmod.engine)
        Base.metadata.create_all(bind=dbmod.engine)
        yield
        Base.metadata.drop_all(bind=dbmod.engine)


@pytest.fixture
def client():
    return TestClient(app)
