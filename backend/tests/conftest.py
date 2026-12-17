"""Shared pytest fixtures using an isolated SQLite database per test session."""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure backend directory is importable and set isolated test DB before importing app
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ["DATABASE_URL"] = "sqlite:///./test_physiotrack.db"
os.environ["SECRET_KEY"] = "test-secret-key-physiotrack-pytest-only-64chars-long-1234567890"
os.environ["ENVIRONMENT"] = "test"

import pytest
from fastapi.testclient import TestClient

from app.database.base import Base
from app.database.session import SessionLocal, engine
from app.main import app
from app.services.seed import seed_scientific_catalogs


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_scientific_catalogs(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_physiotrack.db")
    if db_file.exists():
        db_file.unlink()


@pytest.fixture()
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c
