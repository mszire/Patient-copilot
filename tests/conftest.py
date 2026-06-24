from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.deps import get_agent
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.config import get_settings
from app.agents.triage_agent import TriageAgent


@pytest.fixture
def test_db(tmp_path: Path):
    db_path = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, class_=Session)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestingSessionLocal
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_db):
    app.dependency_overrides[get_agent] = lambda: TriageAgent(get_settings())
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
