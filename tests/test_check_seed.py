"""data/scripts/check_seed.py 확인 (카드 2-2): 데이터 약속 3장과 다른 곳을 찾아 쉬운 말로 알려 주는지."""

import importlib.util
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data" / "scripts"))
_spec = importlib.util.spec_from_file_location("check_seed", ROOT / "data" / "scripts" / "check_seed.py")
check_seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_seed)
_spec2 = importlib.util.spec_from_file_location("build_db", ROOT / "data" / "scripts" / "build_db.py")
build_db = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(build_db)

SOURCES = ("source_id,source_name,source_url,source_type,publication_date,accessed_at,notes\n"
           "1,식약처 API,,mfds_api,,2026-12-08,\n4,올리브영,https://www.oliveyoung.co.kr,retailer_page,,,\n")
PRODUCTS = ("product_id,goods_no,product_name,clean_name,brand,category,volume,price,image_url,ingredients_raw,"
            "functional_check_status,functional_checked_at,verification_status,source_id,product_version\n")
INGREDIENTS = "ingredient_id,standard_name,english_name,aliases,cas_no\n10,정제수,Water,,\n11,향료,,,\n"
LINKS = "product_id,goods_no,ingredient_order,raw_ingredient_name,ingredient_id,mapping_status\n"
FUNCTIONS = "function_id,function_name,definition,taxonomy_version\nFT01,미백,,1.0\n"
CLAIMS = ("product_id,functional_category_id,api_efficacy_text,spf,pa,registration_status,mfds_report_no,"
          "active_ingredient,is_estimated,source_id,mapping_status,verification_status,reviewed_at,taxonomy_version\n")


def _product(pid, goods, status="registered", checked="2026-12-08", category="toner", verification="verified"):
    return f"{pid},{goods},토너 {pid},토너 {pid},브랜드A,{category},200ml,10000,,정제수,{status},{checked},{verification},4,2026-12-10\n"


def _seed(tmp_path, **files) -> Path:
    """좋은 seed 한 벌을 만들고, files로 받은 파일만 바꿔 쓴다."""
    seed = tmp_path / "seed"
    seed.mkdir(parents=True, exist_ok=True)
    base = {
        "sources.csv": SOURCES,
        "products.csv": PRODUCTS + _product(1, "G1") + _product(2, "G2", status="unconfirmed", checked=""),
        "ingredients.csv": INGREDIENTS,
        "product_ingredients.csv": LINKS + "1,G1,1,정제수,10,mapped\n1,G1,2,모르는성분,,unconfirmed\n",
        "functions.csv": FUNCTIONS,
        "functional_claims.csv": CLAIMS + "1,FT01,피부의 미백에 도움,,,reported,,,false,1,mapped,not_reviewed,,1.0\n",
    }
    base.update({k.replace("__", "."): v for k, v in files.items()})
    for name, text in base.items():
        (seed / name).write_text(text, encoding="utf-8-sig")  # 엑셀 "CSV UTF-8"처럼 BOM
    return seed


def _check(seed):
    return check_seed.check(seed, taxonomy_version="1.0")


def _problems(group) -> str:
    return "\n".join(f"{f} {p} {w}" for (f, p), ws in group.items() for w in ws)


def test_good_seed_has_no_errors(tmp_path):
    report = _check(_seed(tmp_path))
    assert report.ok, report.text()
    assert not report.warnings, report.text()
    assert report.rows["products.csv"] == 2


def test_real_seed_folder_has_no_errors():
    """저장소의 data/seed (J의 진짜 데이터) 그대로 DB를 만들 수 있어야 한다."""
    report = check_seed.check(ROOT / "data" / "seed")
    assert report.ok, report.text()


def test_missing_column_is_error_and_extra_or_reordered_is_warning(tmp_path):
    seed = _seed(tmp_path, ingredients__csv="ingredient_id,english_name,standard_name,aliases,cas_no,memo\n10,Water,정제수,,,x\n11,,향료,,,\n")
    report = _check(seed)
    assert report.ok  # 열이 다 있으면 순서·추가 열은 오류가 아님
    text = _problems(report.warnings)
    assert "약속에 없는 열이 있어요: memo" in text
    assert "열 순서가 약속과 달라요" in text

    seed2 = _seed(tmp_path / "b", products__csv="product_id,goods_no,product_name\n1,G1,토너\n")
    assert "첫 줄에 이 열이 없어요: clean_name, brand, category" in _problems(_check(seed2).errors)


@pytest.mark.parametrize(
    ("row", "expected"),
    [
        ("3,G3,토너 3,토너 3,브랜드A,toner,200ml,10000,,,registered,,,4,\n", "'verification_status'은 꼭 있어야 하는데 비어 있어요"),
        ("3,G3,토너 3,토너 3,브랜드A,스킨/토너,200ml,10000,,,registered,,verified,4,\n", "'category'은 정해진 코드만 써요"),
        ("3,G3,토너 3,토너 3,브랜드A,toner,200ml,10000,,,registered,2026.12.08,verified,4,\n", "날짜 YYYY-MM-DD"),
        ("3,G3,토너 3,토너 3,브랜드A,toner,200ml,10000,www.x.com,,registered,,verified,4,\n", "http:// 또는 https://"),
        ("3,G3,토너 3,토너 3,브랜드A,toner,NULL,10000,,,registered,,verified,4,\n", "'volume'에 'NULL'가 있어요"),
        ("A3,G3,토너 3,토너 3,브랜드A,toner,200ml,10000,,,registered,,verified,4,\n", "'product_id'은 숫자(정수)여야 해요"),
        ("3,G3,토너 3,토너 3,브랜드A,toner,200ml,10000,,,registered,,verified,9,\n", "'source_id' 번호가 sources.csv에 없어요"),
        ("3,G1,토너 3,토너 3,브랜드A,toner,200ml,10000,,,registered,,verified,4,\n", "같은 goods_no가 두 번 있어요"),
    ],
)
def test_product_value_errors_name_the_line(tmp_path, row, expected):
    seed = _seed(tmp_path, products__csv=PRODUCTS + _product(1, "G1") + _product(2, "G2", "unconfirmed", "") + row)
    report = _check(seed)
    errors = _problems(report.errors)
    assert expected in errors
    assert "4번째 줄" in errors  # 머리줄 + 2줄 다음 → 4번째 줄


def test_links_rules(tmp_path):
    seed = _seed(tmp_path, product_ingredients__csv=LINKS
                 + "1,G1,1,정제수,10,mapped\n"
                 + "1,G1,1,글리세린,11,mapped\n"      # 같은 product_id+ingredient_order
                 + "1,G1,3,모르는성분,,mapped\n"      # 빈칸인데 mapped
                 + "1,G9,4,향료,11,mapped\n"          # goods_no가 제품과 다름
                 + "7,G7,1,정제수,10,mapped\n"        # 없는 제품
                 + "1,G1,5,버터,999,mapped\n")        # 없는 성분
    errors = _problems(_check(seed).errors)
    assert "같은 product_id+ingredient_order가 두 번 있어요 3번째 줄 '1/1' (2번째 줄과 같음)" in errors
    assert "ingredient_id가 빈칸이면 mapping_status는 unconfirmed" in errors
    assert "goods_no가 products.csv의 같은 product_id와 달라요" in errors
    assert "'product_id' 번호가 products.csv에 없어요 6번째 줄 '7'" in errors
    assert "'ingredient_id' 번호가 ingredients.csv에 없어요 7번째 줄 '999'" in errors


def test_claims_rules_and_taxonomy_warning(tmp_path):
    seed = _seed(tmp_path, functional_claims__csv=CLAIMS
                 + "1,FT01,미백,,,reported,,,false,1,mapped,not_reviewed,,2026-12-10\n"
                 + "2,FT01,미백,,,보고,,,예,1,mapped,not_reviewed,,1.0\n"
                 + "1,FT09,미백,,,false,1,mapped,not_reviewed,,1.0\n")
    report = _check(seed)
    errors = _problems(report.errors)
    assert "registered인 제품만" in errors                          # 2번 제품은 unconfirmed
    assert "'registration_status'은 정해진 코드만" in errors
    assert "'is_estimated'은 true 또는 false" in errors
    assert "'functional_category_id' 번호가 functions.csv에 없어요" in errors
    assert "taxonomy_version이 '2026-12-10'인 줄이 1개예요" in _problems(report.warnings)


def test_report_text_shows_few_lines_and_counts_rest(tmp_path):
    rows = "".join(f"{i},G{i},토너,토너,브랜드A,toner,200ml,10000,,,registered,,,4,\n" for i in range(1, 11))
    report = _check(_seed(tmp_path, products__csv=PRODUCTS + rows, functional_claims__csv=CLAIMS,
                          product_ingredients__csv=LINKS))
    text = report.text()
    assert "(10곳)" in text and "외 5곳" in text
    assert text.count("번째 줄") == check_seed.SHOW_PER_PROBLEM


def test_build_stops_and_keeps_old_db_when_check_fails(tmp_path):
    good = _seed(tmp_path)
    db = tmp_path / "t.db"
    build_db.build(db, seed_dir=good)
    assert sqlite3.connect(db).execute("select count(*) from product").fetchone() == (2,)

    (good / "products.csv").write_text(PRODUCTS + _product(1, "G1", category="토너"), encoding="utf-8-sig")
    with pytest.raises(build_db.SeedError, match="seed CSV 검사에서 오류"):
        build_db.build(db, seed_dir=good)
    assert db.exists()  # 검사에서 멈추면 쓰던 DB를 지우지 않음


def test_build_passes_warnings_out(tmp_path):
    seed = _seed(tmp_path, functions__csv="function_id,function_name,definition,taxonomy_version\nFT01,미백,,0.9\n")
    warnings: list[str] = []
    build_db.build(tmp_path / "t.db", seed_dir=seed, warnings=warnings)
    assert warnings and "functions.csv" in warnings[0]


# ── J-2: 태그 B 파일 2개 (데이터 약속 v0.9 3-9·3-10)와 기능성 새 칸 ─────────

TAGB_FUNCTIONS = FUNCTIONS + "GT01,보습,,1.0\n"
TAGB_SOURCES = SOURCES + "8,문헌,,literature,,,\n"
INGREDIENT_FUNCTIONS = ("ingredient_id,function_id,evidence_summary,source_id,verification_status,reviewed_at\n"
                        "10,GT01,요약(PMID 1),8,in_review,\n")
GENERAL_TAGS = "product_id,function_id,ingredient_id,raw_ingredient_name\n"


def _tagb_seed(tmp_path, tags):
    return _seed(tmp_path, functions__csv=TAGB_FUNCTIONS, sources__csv=TAGB_SOURCES,
                 ingredient_functions__csv=INGREDIENT_FUNCTIONS, product_general_tags__csv=GENERAL_TAGS + tags)


def test_tag_b_files_pass_and_load_into_db(tmp_path):
    seed = _tagb_seed(tmp_path, "1,GT01,10,정제수\n")
    report = _check(seed)
    assert report.ok, report.text()
    db = tmp_path / "t.db"
    counts = build_db.build(db, seed_dir=seed)
    assert counts["ingredient_functions.csv"] == 1 and counts["product_general_tags.csv"] == 1
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT raw_ingredient_name FROM product_general_tag").fetchone() == ("정제수",)


def test_tag_b_link_rules(tmp_path):
    report = _check(_tagb_seed(tmp_path, "1,GT01,11,향료\n1,FT01,10,정제수\n"))
    text = _problems(report.errors)
    assert "ingredient_functions.csv에 없어요" in text           # 11번 성분은 태그 B 근거가 없음
    assert "전성분(product_ingredients.csv)에 이 성분이" in text   # 1번 제품에 11번(향료)이 없음
    assert "GT01~GT05만" in text                                 # FT 태그를 태그 B에 넣음


def test_claims_new_columns_are_not_warned(tmp_path):
    claims = ("product_id,functional_category_id,api_efficacy_text,spf,pa,registration_status,mfds_report_no,"
              "active_ingredient,is_estimated,source_id,mapping_status,verification_status,reviewed_at,taxonomy_version\n"
              "1,FT01,피부의 미백에 도움,,,reported,2025062423,,false,1,mapped,not_reviewed,,1.0\n")
    seed = _seed(tmp_path, functional_claims__csv=claims)
    report = _check(seed)
    assert report.ok and not report.warnings, report.text()
    db = tmp_path / "t.db"
    build_db.build(db, seed_dir=seed)
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT mfds_report_no FROM functional_cosmetics_claim").fetchone() == ("2025062423",)


# ── J-6: 오일류 파일 2개 (데이터 약속 v0.10 3-11·3-12) ─────────────────────

OIL_TYPES_CSV = ("ingredient_id,oil_type,kcia_definition,source_id\n"
                 "10,oil,정의,7\n")
OIL_SOURCES = SOURCES + "7,KCIA 성분사전,,manual,,,\n"
PRODUCT_OILS = "product_id,oil_type,ingredient_id,raw_ingredient_name\n"


def _oil_seed(tmp_path, rows):
    return _seed(tmp_path, sources__csv=OIL_SOURCES, ingredient_oil_types__csv=OIL_TYPES_CSV,
                 product_oil_ingredients__csv=PRODUCT_OILS + rows)


def test_oil_files_pass_and_load_into_db(tmp_path):
    seed = _oil_seed(tmp_path, "1,oil,10,정제수\n")
    report = _check(seed)
    assert report.ok, report.text()
    db = tmp_path / "t.db"
    counts = build_db.build(db, seed_dir=seed)
    assert counts["ingredient_oil_types.csv"] == 1 and counts["product_oil_ingredients.csv"] == 1
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT oil_type, raw_ingredient_name FROM product_oil_ingredient").fetchone() == ("oil", "정제수")


def test_oil_rules(tmp_path):
    report = _check(_oil_seed(tmp_path, "1,silicone,10,정제수\n2,oil,10,정제수\n1,wax,10,정제수\n"))
    text = _problems(report.errors)
    assert "ingredient_oil_types.csv의 같은 성분과 달라요" in text   # 10번은 oil인데 silicone
    assert "전성분(product_ingredients.csv)에 이 성분이" in text      # 2번 제품 전성분엔 정제수가 없음
    assert "wax" in text                                            # 정해진 코드가 아님


def test_clean_name_is_required(tmp_path):
    row = _product(1, 'G1').replace('토너 1,토너 1,', '토너 1,,')
    report = _check(_seed(tmp_path, products__csv=PRODUCTS + row))
    assert "'clean_name'은 꼭 있어야 하는데 비어 있어요" in _problems(report.errors)
