"""data/scripts/build_db.py 확인: 표가 만들어지고, seed가 들어가고, 틀린 줄을 알려 주는지."""

import importlib.util
import sqlite3
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_db", ROOT / "data" / "scripts" / "build_db.py")
build_db = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_db)


def _write(path: Path, text: str) -> None:
    # 엑셀 "CSV UTF-8"처럼 BOM을 붙여 저장
    path.write_text(text, encoding="utf-8-sig")


def test_builds_with_real_seed_folder(tmp_path):
    """저장소의 data/seed 그대로 만들 수 있어야 한다 (J의 CSV가 아직 없어도)."""
    db = tmp_path / "t.db"
    result = build_db.build(db)
    assert result["functions.csv"] == 5
    assert result["profile_options.csv"] == 16
    conn = sqlite3.connect(db)
    tables = {r[0] for r in conn.execute("select name from sqlite_master where type='table'")}
    assert {"product", "app_user", "user_routine_item", "analysis_run"} <= tables


def test_loads_sample_csv_and_skips_extra_columns(tmp_path):
    seed = tmp_path / "seed"
    seed.mkdir()
    _write(seed / "products.csv",
           "product_id,goods_no,product_name,brand,category,volume,image_url,ingredients_raw,"
           "functional_check_status,functional_checked_at,verification_status,source_id,product_version\n"
           "1,G1,토너 X,브랜드A,toner,200ml,,정제수,unconfirmed,,,,\n")
    _write(seed / "ingredients.csv", "ingredient_id,standard_name,english_name,aliases,cas_no\n10,정제수,Water,,\n")
    _write(seed / "product_ingredients.csv",
           "product_id,goods_no,ingredient_order,raw_ingredient_name,ingredient_id,mapping_status\n"
           "1,G1,1,정제수,10,mapped\n1,G1,2,모르는성분,,unconfirmed\n")
    result = build_db.build(tmp_path / "t.db", seed_dir=seed)
    assert result["products.csv"] == 1
    assert result["product_ingredients.csv"] == 2
    assert result["sources.csv"] == -1  # 없는 파일은 건너뜀


def test_reports_bad_code_with_line_number(tmp_path):
    seed = tmp_path / "seed"
    seed.mkdir()
    _write(seed / "products.csv",
           "product_id,goods_no,product_name,brand,category,functional_check_status\n"
           "1,G1,토너 X,브랜드A,toner,unconfirmed\n"
           "2,G2,토너 Y,브랜드A,toner,N\n")
    db = tmp_path / "t.db"
    with pytest.raises(build_db.SeedError, match="products.csv 3번째 줄"):
        build_db.build(db, seed_dir=seed)
    assert not db.exists()  # 실패하면 반쯤 만든 DB를 남기지 않음
