"""DB 연결 (공통규칙 0장: SQLAlchemy, DATABASE_URL만 바꿔 SQLite ↔ Supabase PostgreSQL 전환).

기능 코드는 `repository.py`에서 `get_db`로 받은 세션만 쓴다.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from backend.config import APP_ENV, DATABASE_URL
from backend.common.db_settings import engine_settings

connection_url, options = engine_settings(DATABASE_URL, production=APP_ENV == "production")
engine = create_engine(connection_url, **options)

if DATABASE_URL.startswith("sqlite"):
    # SQLite는 연결할 때마다 켜야 표 연결 규칙(사용자 지우면 그 데이터도 지우기 등)이 동작한다 (schema.sql 2장).
    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _record):
        dbapi_connection.execute("PRAGMA foreign_keys = ON")
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Iterator[Session]:
    """요청 하나 동안 쓸 DB 세션. FastAPI `Depends(get_db)`로 받는다."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
