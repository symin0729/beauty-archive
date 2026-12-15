"""개발용 DB 만들기 (공통규칙 2.1 "개발용 DB 만들기"). 관리: M

실행 (저장소 맨 위 폴더에서, 가상환경을 켠 상태로):
    python data/scripts/build_db.py

하는 일
1. 기존 개발용 DB 파일을 지우고 새로 만든다 (테스트로 넣은 화장대·기록도 지워짐).
2. backend/common/schema.sql 대로 표를 만든다.
3. products.csv·allergens.csv가 있으면 product_allergens.csv를 새로 만든다 (make_product_allergens.py, 카드 2-1).
4. seed CSV를 검사한다 (check_seed.py, 카드 2-2). ❌ 오류가 있으면 DB를 만들지 않고 틀린 곳을 알려 준다.
   ⚠️ 확인 필요는 알려만 주고 DB는 만든다.
5. data/seed/ 에 있는 CSV를 순서대로 넣는다. 아직 없는 파일은 건너뛴다.

검사만 하고 싶으면: python data/scripts/check_seed.py
개발용 SQLite만 지원한다. 배포 DB(Cloud SQL)는 배포할 때 따로 정한다.
"""

from __future__ import annotations

import csv
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_seed  # noqa: E402
import make_product_allergens  # noqa: E402
from backend.config import DATABASE_URL  # noqa: E402

SCHEMA_PATH = BASE_DIR / "backend" / "common" / "schema.sql"
SEED_DIR = BASE_DIR / "data" / "seed"

# (CSV 파일, 넣을 표). 다른 표를 가리키는 표가 뒤에 오도록 순서를 지킨다.
SEED_FILES: list[tuple[str, str]] = [
    ("sources.csv", "evidence_source"),
    ("products.csv", "product"),
    ("ingredients.csv", "ingredient"),
    ("product_ingredients.csv", "product_ingredient"),
    ("functions.csv", "function"),
    ("functional_claims.csv", "functional_cosmetics_claim"),
    ("ingredient_functions.csv", "ingredient_function"),  # 태그 B (데이터 약속 v0.9 3-9)
    ("product_general_tags.csv", "product_general_tag"),  # 태그 B 제품별 (3-10). ingredient_function 뒤
    ("allergens.csv", "allergen"),
    ("product_allergens.csv", "product_allergen"),
    ("ingredient_oil_types.csv", "ingredient_oil_type"),  # 오일류 (데이터 약속 v0.10 3-11)
    ("product_oil_ingredients.csv", "product_oil_ingredient"),  # 제품별 오일류 (3-12)
    ("profile_options.csv", "profile_option"),
]

# 참/거짓 열 (CSV의 true/false를 1/0으로 바꿔 넣음)
BOOLEAN_COLUMNS = {"is_estimated"}
TRUE_VALUES = {"true", "1", "yes", "y", "참"}
FALSE_VALUES = {"false", "0", "no", "n", "거짓"}


class SeedError(Exception):
    """사람이 읽을 수 있는 seed 오류."""


def sqlite_path_from_url(url: str) -> Path:
    if not url.startswith("sqlite:///"):
        raise SeedError(
            f"build_db.py는 개발용 SQLite만 지원해요. .env의 DATABASE_URL을 비우거나 sqlite:/// 주소로 바꿔 주세요."
        )
    path = Path(url.removeprefix("sqlite:///"))
    return path if path.is_absolute() else (BASE_DIR / path)


def table_columns(conn: sqlite3.Connection, table: str) -> list[str]:
    return [row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')]


def convert(column: str, value: str, file_name: str, line_no: int):
    value = value.strip()
    if value == "":
        return None  # 빈칸은 "값 없음"
    if column in BOOLEAN_COLUMNS:
        low = value.lower()
        if low in TRUE_VALUES:
            return 1
        if low in FALSE_VALUES:
            return 0
        raise SeedError(f"{file_name} {line_no}번째 줄: {column} 값 '{value}'는 true 또는 false여야 해요.")
    return value


def load_csv(conn: sqlite3.Connection, csv_path: Path, table: str) -> int:
    """CSV 한 개를 표에 넣고, 넣은 줄 수를 돌려준다."""
    columns = table_columns(conn, table)
    # utf-8-sig: 엑셀 "CSV UTF-8"이 붙이는 BOM 표시를 떼고 읽는다.
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        header = [h.strip() for h in (reader.fieldnames or [])]
        # clean_name도 schema와 CSV의 같은 이름으로 자동 적재한다 (데이터 약속 v0.13).
        use = [c for c in columns if c in header]  # CSV에만 있는 대조용 열(goods_no 등)은 넣지 않음
        if not use:
            raise SeedError(f"{csv_path.name}: 표 '{table}'와 같은 이름의 열이 하나도 없어요. 첫 줄(열 이름)을 확인해 주세요.")
        placeholders = ", ".join("?" for _ in use)
        sql = f'INSERT INTO "{table}" ({", ".join(chr(34) + c + chr(34) for c in use)}) VALUES ({placeholders})'
        count = 0
        for line_no, row in enumerate(reader, start=2):  # 1번째 줄은 열 이름
            row = {(k or "").strip(): (v or "") for k, v in row.items()}
            values = [convert(c, row.get(c, ""), csv_path.name, line_no) for c in use]
            try:
                conn.execute(sql, values)
            except sqlite3.IntegrityError as e:
                raise SeedError(
                    f"{csv_path.name} {line_no}번째 줄을 넣지 못했어요: {e}\n"
                    "  - NOT NULL: 꼭 있어야 하는 값이 비어 있어요.\n"
                    "  - CHECK: 정해진 코드값(공통규칙 1.5)이 아니에요.\n"
                    "  - UNIQUE / PRIMARY KEY: 같은 번호가 두 번 있어요.\n"
                    "  - FOREIGN KEY: 다른 파일에 없는 번호를 가리켜요 (예: products.csv에 없는 product_id)."
                ) from e
            count += 1
    return count


def build(
    db_path: Path,
    seed_dir: Path = SEED_DIR,
    schema_path: Path = SCHEMA_PATH,
    warnings: list[str] | None = None,
) -> dict[str, int]:
    """DB를 새로 만들고 {CSV 파일: 넣은 줄 수}를 돌려준다. 없는 파일은 -1.

    seed 검사(check_seed.py)에서 ❌ 오류가 나오면 SeedError로 멈춘다 (기존 DB는 그대로 둠).
    ⚠️ 확인 필요가 있으면 warnings 목록에 그 글을 넣어 준다.
    """
    try:
        make_product_allergens.make(seed_dir)  # 제품이 바뀌어도 알레르기 목록이 옛것으로 남지 않게
    except (ValueError, KeyError) as e:
        raise SeedError(f"product_allergens.csv를 만들지 못했어요: {e}") from e
    report = check_seed.check(seed_dir)
    if not report.ok:
        raise SeedError(
            f"seed CSV 검사에서 오류 {report.error_count()}곳을 찾았어요 (데이터 약속 3장).\n{report.text()}"
        )
    if warnings is not None and report.warnings:
        warnings.append(report.text())
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        result: dict[str, int] = {}
        for file_name, table in SEED_FILES:
            path = seed_dir / file_name
            result[file_name] = load_csv(conn, path, table) if path.exists() else -1
        conn.commit()
        return result
    except Exception:
        conn.close()
        db_path.unlink(missing_ok=True)  # 반쯤 만든 DB를 남기지 않음
        raise
    finally:
        conn.close()


def main() -> int:
    try:
        db_path = sqlite_path_from_url(DATABASE_URL)
        warnings: list[str] = []
        result = build(db_path, warnings=warnings)
    except SeedError as e:
        print(f"❌ DB를 만들지 못했어요.\n{e}")
        return 1
    print(f"✅ 개발용 DB를 만들었어요: {db_path.name}")
    for file_name, count in result.items():
        print(f"  - {file_name}: " + ("아직 없음 (건너뜀)" if count < 0 else f"{count}줄"))
    for text in warnings:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
