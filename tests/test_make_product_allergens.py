"""카드 2-1: product_allergens.csv 만들기 (데이터 약속 3-7·4-1·4-4)."""

import csv
import importlib.util
from pathlib import Path

import pytest

BASE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("make_pa", BASE / "data/scripts/make_product_allergens.py")
make_pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make_pa)

TABLE = make_pa.load_match_table([
    {"allergen_id": "1", "allergen_name": "아밀신남알", "match_names": "아밀신남알"},
    {"allergen_id": "17", "allergen_name": "리날룰", "match_names": "리날룰"},
    {"allergen_id": "20", "allergen_name": "시트로넬롤", "match_names": "시트로넬롤|시트로넬올"},
    {"allergen_id": "22", "allergen_name": "헥실신남알", "match_names": "헥실신남알"},
])


def test_exact_match_after_stripping_marks():
    raw = "정제수, 리날룰(0.01%), 시트로넬올*, 1,2-헥산다이올"
    assert make_pa.match_product(raw, TABLE) == [(17, "리날룰(0.01%)"), (20, "시트로넬올*")]


def test_partial_name_is_not_a_match():
    assert make_pa.match_product("헥실신남알, 신남알, 아밀신남알추출물", TABLE) == [(22, "헥실신남알")]


def test_same_allergen_twice_kept_once():
    assert make_pa.match_product("시트로넬롤, 시트로넬올", TABLE) == [(20, "시트로넬롤")]


def test_first_option_only():
    raw = "[타입1] 정제수, 리날룰 || [타입2] 정제수, 시트로넬올"
    assert make_pa.match_product(raw, TABLE) == [(17, "리날룰")]


def test_no_ingredients():
    assert make_pa.match_product(None, TABLE) == [] and make_pa.match_product("", TABLE) == []


def test_same_name_in_two_allergens_stops():
    with pytest.raises(ValueError):
        make_pa.load_match_table([
            {"allergen_id": "1", "allergen_name": "가", "match_names": "가|나"},
            {"allergen_id": "2", "allergen_name": "나", "match_names": "나"},
        ])


def _write(path, header, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def test_make_writes_csv(tmp_path):
    assert make_pa.make(tmp_path) is None  # 입력 파일이 없으면 만들지 않음
    _write(tmp_path / "products.csv", ["product_id", "ingredients_raw"], [["2", "정제수, 리날룰"], ["1", "시트로넬올, 리날룰"], ["3", ""]])
    _write(tmp_path / "allergens.csv", ["allergen_id", "allergen_name", "match_names", "source_id"],
           [["17", "리날룰", "리날룰", "3"], ["20", "시트로넬롤", "시트로넬롤|시트로넬올", "3"]])
    assert make_pa.make(tmp_path) == 3
    with (tmp_path / "product_allergens.csv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows == [["product_id", "allergen_id", "raw_ingredient_name"],
                    ["1", "17", "리날룰"], ["1", "20", "시트로넬올"], ["2", "17", "리날룰"]]
