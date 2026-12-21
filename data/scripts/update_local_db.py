"""기존 개발용 SQLite의 데이터와 기록을 보존하며 현재 구조로 갱신해요.

실행: python data/scripts/update_local_db.py
변경 전 같은 폴더에 백업을 남겨요. 운영 PostgreSQL에는 실행하지 않아요.
"""

from __future__ import annotations

from datetime import datetime
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

VANITY_COLUMNS = {
    "opened_at": "TEXT", "expiration_date": "TEXT", "rating": "INTEGER",
    "user_notes": "TEXT", "season": "TEXT", "is_stored": "INTEGER DEFAULT 0",
}


def update_local_db(path: Path) -> dict:
    if not path.is_file():
        raise ValueError("기존 로컬 DB가 없어요. 먼저 개발용 DB를 만들어 주세요.")
    target = sqlite3.connect(":memory:")
    target.executescript((ROOT / "backend/common/schema.sql").read_text(encoding="utf-8"))
    definitions = dict(target.execute(
        "SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ))
    target.close()
    conn = sqlite3.connect(path)
    try:
        tables = dict(conn.execute("SELECT name, sql FROM sqlite_master WHERE type='table'"))
        if not {"product", "app_user", "user_vanity_product", "user_routine_item"} <= tables.keys():
            raise ValueError("뷰티 아카이브 개발용 DB인지 확인해 주세요.")
        columns = {r[1] for r in conn.execute("PRAGMA table_info(user_vanity_product)")}
        missing_columns = [name for name in VANITY_COLUMNS if name not in columns]
        missing_tables = [name for name in definitions if name not in tables]
        routine_pk = [r[1] for r in sorted(conn.execute("PRAGMA table_info(user_routine_item)"), key=lambda r: r[5]) if r[5]]
        rebuild_routine = "'day'" not in tables["user_routine_item"] or routine_pk != ["user_id", "routine_type", "category", "product_id"]
        rebuild_analysis = "analysis_run" in tables and "'day'" not in tables["analysis_run"]
        if not (missing_columns or missing_tables or rebuild_routine or rebuild_analysis):
            return {"backup": None, "columns": [], "tables": [], "routine_updated": False, "analysis_updated": False}

        backup = path.with_name(f"{path.stem}.before-update-{datetime.now():%Y%m%d-%H%M%S-%f}.db")
        with closing(sqlite3.connect(backup)) as copy:
            conn.backup(copy)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN IMMEDIATE")
        for name in missing_columns:
            conn.execute(f"ALTER TABLE user_vanity_product ADD COLUMN {name} {VANITY_COLUMNS[name]}")
        for name in missing_tables:
            conn.execute(definitions[name])
        for table, rebuild in (("user_routine_item", rebuild_routine), ("analysis_run", rebuild_analysis)):
            if not rebuild:
                continue
            # 예전 main·sub 이름, 배정과 저장된 분석 결과를 그대로 보존해요.
            indexes = [r[0] for r in conn.execute(
                "SELECT sql FROM sqlite_master WHERE tbl_name=? AND type IN ('index','trigger') AND sql IS NOT NULL", (table,)
            )]
            names = ', '.join('"' + r[1].replace('"', '""') + '"' for r in conn.execute(f'PRAGMA table_info({table})'))
            conn.execute(definitions[table].replace(f"CREATE TABLE {table}", f"CREATE TABLE {table}_updated", 1))
            conn.execute(f"INSERT INTO {table}_updated ({names}) SELECT {names} FROM {table}")
            conn.execute(f"DROP TABLE {table}")
            conn.execute(f"ALTER TABLE {table}_updated RENAME TO {table}")
            for statement in indexes:
                conn.execute(statement)
        if conn.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("데이터 연결을 확인하지 못해 갱신을 취소했어요. 백업은 보존돼요.")
        conn.commit()
        return {"backup": str(backup), "columns": missing_columns, "tables": missing_tables, "routine_updated": rebuild_routine, "analysis_updated": rebuild_analysis}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    from backend.config import APP_ENV, DATABASE_URL
    from sqlalchemy.engine import make_url

    url = make_url(DATABASE_URL)
    if APP_ENV == "production" or url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
        raise SystemExit("이 도구는 기존 개발용 SQLite 파일에만 실행할 수 있어요.")
    result = update_local_db(Path(url.database))
    print("로컬 DB 구조를 확인했어요. 기존 제품·화장대·루틴·기록은 보존돼요.")
    print(f"추가 열 {len(result['columns'])}개 · 추가 표 {len(result['tables'])}개 · 루틴 구조 갱신 {result['routine_updated']} · 분석 구조 갱신 {result['analysis_updated']}")
    if result["backup"]:
        print(f"백업: {result['backup']}")
