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


# 데이터 약속 3-1 열 그대로 (검사 기능이 열 이름·순서를 보므로 테스트 CSV도 약속 모양으로)
PRODUCTS_HEADER = ("product_id,goods_no,product_name,clean_name,brand,category,volume,price,image_url,ingredients_raw,"
                   "functional_check_status,functional_checked_at,verification_status,source_id,product_version\n")


def _product(pid, goods, name, status="unconfirmed", verification="verified", raw="정제수"):
    return f"{pid},{goods},{name},{name},브랜드A,toner,200ml,10000,,{raw},{status},,{verification},,\n"


def test_builds_with_real_seed_folder(tmp_path):
    """저장소의 data/seed 그대로 만들 수 있어야 한다 (J의 CSV가 아직 없어도)."""
    db = tmp_path / "t.db"
    result = build_db.build(db)
    assert result["functions.csv"] == 10  # FT01~FT05 + 태그 B GT01~GT05 (J-2)
    assert result["product_general_tags.csv"] > 0 and result["ingredient_functions.csv"] > 0
    assert result["ingredient_oil_types.csv"] > 0 and result["product_oil_ingredients.csv"] > 0  # J-6
    assert result["profile_options.csv"] == 16
    import csv
    with (ROOT / 'data/seed/products.csv').open(encoding='utf-8-sig', newline='') as source:
        expected = {int(row['product_id']): row['clean_name'] for row in csv.DictReader(source)}
    with sqlite3.connect(db) as loaded:
        assert dict(loaded.execute('SELECT product_id, clean_name FROM product')) == expected
        assert 'idx_product_clean_name' in {row[1] for row in loaded.execute('PRAGMA index_list(product)')}
    conn = sqlite3.connect(db)
    tables = {r[0] for r in conn.execute("select name from sqlite_master where type='table'")}
    assert {"product", "app_user", "user_routine_item", "analysis_run"} <= tables


def test_loads_sample_csv_and_skips_extra_columns(tmp_path):
    seed = tmp_path / "seed"
    seed.mkdir()
    _write(seed / "products.csv", PRODUCTS_HEADER + _product(1, "G1", "토너 X"))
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
           PRODUCTS_HEADER + _product(1, "G1", "토너 X") + _product(2, "G2", "토너 Y", status="N"))
    db = tmp_path / "t.db"
    with pytest.raises(build_db.SeedError, match=r"(?s)functional_check_status.*3번째 줄 'N'"):
        build_db.build(db, seed_dir=seed)
    assert not db.exists()  # 실패하면 반쯤 만든 DB를 남기지 않음


def test_loads_data_contract_v06_shape(tmp_path):
    """데이터 약속 v0.6: allergens.csv의 match_names가 들어가고, registration_status 빈칸이 허용된다."""
    seed = tmp_path / "seed"
    seed.mkdir()
    _write(seed / "sources.csv", "source_id,source_name,source_url,source_type,publication_date,accessed_at,notes\n"
           "1,식약처 API,,mfds_api,,,\n3,식약처 고시 알레르기,,mfds_notice,,,\n")
    _write(seed / "products.csv", PRODUCTS_HEADER + _product(8, "G8", "토너 X", status="registered"))
    _write(seed / "functions.csv", "function_id,function_name,definition,taxonomy_version\nFT01,미백,,1.0\n")
    _write(seed / "functional_claims.csv",
           "product_id,functional_category_id,api_efficacy_text,spf,pa,registration_status,mfds_report_no,"
           "active_ingredient,is_estimated,source_id,mapping_status,verification_status,reviewed_at,taxonomy_version\n"
           "8,FT01,피부의 미백에 도움,,,,,나이아신아마이드,false,1,mapped,not_reviewed,,1.0\n")
    _write(seed / "allergens.csv", "allergen_id,allergen_name,match_names,source_id\n"
           "1,시트로넬롤,시트로넬롤|시트로넬올,3\n")
    db = tmp_path / "t.db"
    result = build_db.build(db, seed_dir=seed)
    assert result["functional_claims.csv"] == 1
    assert result["allergens.csv"] == 1
    conn = sqlite3.connect(db)
    assert conn.execute("select match_names from allergen").fetchone() == ("시트로넬롤|시트로넬올",)
    assert conn.execute("select registration_status from functional_cosmetics_claim").fetchone() == (None,)
