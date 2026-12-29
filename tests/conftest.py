"""여러 테스트가 같이 쓰는 준비물.

- `db_session`: 테스트마다 build_db.py로 빈 DB를 새로 만든다. 개발용 DB는 건드리지 않는다.
  seed는 M이 만드는 기본 파일(태그 사전·프로필 선택지)만 넣는다. J의 진짜 데이터가 바뀌어도 테스트 결과가 바뀌지 않게,
  제품은 테스트마다 가짜 데이터를 직접 넣는다.
- `client`: 그 DB를 쓰는 테스트용 브라우저.
- `guest_client`: 시작 화면에서 동의까지 마친(쿠키가 있는) 브라우저.
"""

import importlib.util
import shutil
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

# 테스트 DB에 넣는 seed (데이터 약속 3-8, M이 만드는 파일)
BASE_SEED_FILES = ("functions.csv", "profile_options.csv")


@pytest.fixture
def db_session(tmp_path):
    db_path = tmp_path / "test.db"
    seed = tmp_path / "seed"
    seed.mkdir()
    for name in BASE_SEED_FILES:
        shutil.copy(ROOT / "data" / "seed" / name, seed / name)
    build_db.build(db_path, seed_dir=seed)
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
    res = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on", "skin_condition_agreed": "on"}, follow_redirects=False)
    assert res.status_code == 303
    return client


@pytest.fixture
def member_client(client, db_session):
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on", "skin_condition_agreed": "on"}, follow_redirects=False)
    res = client.get("/auth/callback/kakao?code=test_kakao_user&return_to=/vanity", follow_redirects=False)
    assert res.status_code == 303
    return client



@pytest.fixture(autouse=True)
def _no_eve_route_log(monkeypatch):
    """이브 처리 단계 기록은 개발용 DB에 쌓이지 않게 테스트에서 꺼요. 기록을 시험하는 테스트만 다시 켜요."""
    monkeypatch.setenv("EVE_ROUTE_LOG", "0")
