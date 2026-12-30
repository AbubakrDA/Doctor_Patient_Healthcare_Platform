import os

os.environ["DATABASE_URL"] = "sqlite:///./test_healthcare.db"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import database as dbmod
from app.models import Base
from app.main import app

TEST_DB_URL = "sqlite:///./test_healthcare.db"


@pytest.fixture(autouse=True)
def setup_db():
    engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    dbmod.engine = engine
    dbmod.SessionLocal = SessionLocal
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)
