"""여러 테스트가 같이 쓰는 준비물.

- `db_session`: 테스트마다 build_db.py로 빈 DB를 새로 만든다 (data/seed 포함). 개발용 DB는 건드리지 않는다.
- `client`: 그 DB를 쓰는 테스트용 브라우저.
- `guest_client`: 시작 화면에서 동의까지 마친(쿠키가 있는) 브라우저.
"""

import importlib.util
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from backend.common.db import get_db
from main import app

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_db_for_tests", ROOT / "data" / "scripts" / "build_db.py")
build_db = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_db)


@pytest.fixture
def db_session(tmp_path):
    db_path = tmp_path / "test.db"
    build_db.build(db_path)
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    event.listen(engine, "connect", lambda conn, _r: conn.execute("PRAGMA foreign_keys = ON"))
    Session = sessionmaker(bind=engine)

    def _get_db():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _get_db
    yield Session
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client(db_session):
    return TestClient(app)


@pytest.fixture
def guest_client(client):
    res = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    assert res.status_code == 303
    return client
