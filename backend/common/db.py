"""DB 연결 (공통규칙 0장: SQLAlchemy, DATABASE_URL만 바꿔 SQLite ↔ Cloud SQL 전환).

기능 코드는 `repository.py`에서 `get_db`로 받은 세션만 쓴다.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from backend.config import DATABASE_URL

# SQLite는 요청마다 다른 스레드에서 열릴 수 있어 이 설정이 필요하다.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args)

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
