"""seed CSV 검사 (M 할 일 카드 2-2). 관리: M

DB를 만들기 전에 data/seed/의 CSV가 데이터 약속(docs/03_data-contract.md) 3장 모양과 맞는지 보고,
틀린 줄을 쉬운 말로 알려 준다.

실행 (저장소 맨 위 폴더에서, 가상환경을 켠 상태로):
    python data/scripts/check_seed.py        # 검사만 (DB는 만들지 않음)
    python data/scripts/check_seed.py 폴더    # 다른 폴더의 CSV를 검사 (pre-push 훅이 씀)
    python data/scripts/build_db.py          # 검사 → 통과하면 DB 만들기

결과는 두 가지다.
- ❌ 오류: DB에 넣을 수 없거나 약속과 다른 것. 하나라도 있으면 build_db.py는 DB를 만들지 않는다.
- ⚠️ 확인 필요: DB는 만들 수 있지만 사람이 한 번 봐야 하는 것 (예: 약속에서 ❓로 남은 값).

검사하는 것
1. 열 이름·순서 (3장 각 표의 "열"): 빠진 열은 오류, 순서가 다르거나 모르는 열이 있으면 확인 필요
2. 필수 값 (3장 "필수 = 예"): 비어 있으면 오류
3. 형식: 정수, 날짜(YYYY-MM-DD), 참/거짓(true/false), URL. "NULL", "-", "없음" 같은 빈칸 대신 쓴 글자
4. 코드값 (공통규칙 1.5): 정해진 영어 코드가 아니면 오류
5. 번호: 같은 번호가 두 번 있으면 오류, 다른 파일에 없는 번호를 가리키면 오류
6. 약속의 규칙: ingredient_id가 빈칸이면 mapping_status는 unconfirmed 등 (아래 _extra_checks)
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
SEED_DIR = BASE_DIR / "data" / "seed"

# 한 가지 문제를 줄마다 다 보여 주면 너무 길어서, 같은 문제는 앞의 몇 줄만 보여 주고 나머지는 개수만 센다.
SHOW_PER_PROBLEM = 5

# 빈칸 대신 쓰면 안 되는 글자 (약속 3장 "빈 값")
EMPTY_WORDS = {"null", "none", "nan", "-", "없음", "n/a", "na"}
TRUE_FALSE = {"true", "false"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ── 열 약속 ────────────────────────────────────────────────────────────────
# kind: text / int / date / bool / url / code
@dataclass(frozen=True)
class Col:
    name: str
    required: bool = False
    kind: str = "text"
    codes: tuple[str, ...] = ()
    ref: tuple[str, str] | None = None  # (다른 파일, 그 파일의 열): 이 값이 그 파일에 있어야 함


CATEGORIES = ("cleanser", "toner", "ampoule", "lotion/cream", "suncare")
MAPPING = ("mapped", "unconfirmed")
OIL_TYPES = ("oil", "essential_oil", "silicone", "solubilizer")  # 공통규칙 1.5 oil_type (J-6)

# 파일 이름 → (열 목록, 같으면 안 되는 열 묶음들). 열 순서는 데이터 약속 3장 그대로.
SPECS: dict[str, tuple[list[Col], list[tuple[str, ...]]]] = {
    "sources.csv": (
        [
            Col("source_id", True, "int"),
            Col("source_name", True),
            Col("source_url", kind="url"),
            Col("source_type", True, "code",
                ("mfds_api", "mfds_notice", "retailer_page", "brand_page", "literature", "manual")),
            Col("publication_date", kind="date"),
            Col("accessed_at", kind="date"),
            Col("notes"),
        ],
        [("source_id",)],
    ),
    "products.csv": (
        [
            Col("product_id", True, "int"),
            Col("goods_no", True),
            Col("product_name", True),
            Col("clean_name", True),
            Col("brand", True),
            Col("category", True, "code", CATEGORIES),
            Col("volume"),
            Col("price", kind="int"),
            Col("image_url", kind="url"),
            Col("ingredients_raw"),
            Col("functional_check_status", True, "code", ("registered", "not_registered", "unconfirmed")),
            Col("functional_checked_at", kind="date"),
            Col("verification_status", True, "code",
                ("verified", "partially_verified", "unverifiable", "manual_review")),
            Col("source_id", kind="int", ref=("sources.csv", "source_id")),
            Col("product_version"),
        ],
        [("product_id",), ("goods_no",)],
    ),
    "ingredients.csv": (
        [
            Col("ingredient_id", True, "int"),
            Col("standard_name", True),
            Col("english_name"),
            Col("aliases"),
            Col("cas_no"),
        ],
        [("ingredient_id",)],
    ),
    "product_ingredients.csv": (
        [
            Col("product_id", True, "int", ref=("products.csv", "product_id")),
            Col("goods_no", True),
            Col("ingredient_order", True, "int"),
            Col("raw_ingredient_name", True),
            Col("ingredient_id", kind="int", ref=("ingredients.csv", "ingredient_id")),
            Col("mapping_status", True, "code", MAPPING),
        ],
        [("product_id", "ingredient_order")],
    ),
    "functions.csv": (
        [
            Col("function_id", True),
            Col("function_name", True),
            Col("definition"),
            Col("taxonomy_version", True),
        ],
        [("function_id",)],
    ),
    "functional_claims.csv": (
        [
            Col("product_id", True, "int", ref=("products.csv", "product_id")),
            Col("functional_category_id", True, ref=("functions.csv", "function_id")),
            Col("api_efficacy_text", True),
            Col("spf"),  # v0.9: 자외선 차단(FT03) 줄만
            Col("pa"),
            Col("registration_status", kind="code", codes=("reported", "reviewed", "reported_and_reviewed")),
            Col("mfds_report_no"),  # v0.9: 보고번호(10자리)·심사 품목번호(9자리), 여러 개면 |
            Col("active_ingredient"),
            Col("is_estimated", True, "bool"),
            Col("source_id", kind="int", ref=("sources.csv", "source_id")),
            Col("mapping_status", True, "code", MAPPING),
            Col("verification_status", True, "code", ("not_reviewed", "in_review", "verified", "rejected")),
            Col("reviewed_at", kind="date"),
            Col("taxonomy_version", True),
        ],
        [("product_id", "functional_category_id")],
    ),
    # 태그 B (데이터 약속 v0.9 3-9·3-10, J-2)
    "ingredient_functions.csv": (
        [
            Col("ingredient_id", True, "int", ref=("ingredients.csv", "ingredient_id")),
            Col("function_id", True, ref=("functions.csv", "function_id")),
            Col("evidence_summary", True),
            Col("source_id", True, "int", ref=("sources.csv", "source_id")),
            Col("verification_status", True, "code", ("not_reviewed", "in_review", "verified", "rejected")),
            Col("reviewed_at", kind="date"),
        ],
        [("ingredient_id", "function_id")],
    ),
    "product_general_tags.csv": (
        [
            Col("product_id", True, "int", ref=("products.csv", "product_id")),
            Col("function_id", True, ref=("functions.csv", "function_id")),
            Col("ingredient_id", True, "int", ref=("ingredients.csv", "ingredient_id")),
            Col("raw_ingredient_name", True),
        ],
        [("product_id", "function_id", "ingredient_id")],
    ),
    "allergens.csv": (
        [
            Col("allergen_id", True, "int"),
            Col("allergen_name", True),
            Col("match_names", True),
            Col("source_id", True, "int", ref=("sources.csv", "source_id")),
        ],
        [("allergen_id",), ("allergen_name",)],
    ),
    "product_allergens.csv": (
        [
            Col("product_id", True, "int", ref=("products.csv", "product_id")),
            Col("allergen_id", True, "int", ref=("allergens.csv", "allergen_id")),
            Col("raw_ingredient_name", True),
        ],
        [("product_id", "allergen_id")],
    ),
    # 오일류 (데이터 약속 v0.10 3-11·3-12, J-6)
    "ingredient_oil_types.csv": (
        [
            Col("ingredient_id", True, "int", ref=("ingredients.csv", "ingredient_id")),
            Col("oil_type", True, "code", OIL_TYPES),
            Col("kcia_definition"),
            Col("source_id", True, "int", ref=("sources.csv", "source_id")),
        ],
        [("ingredient_id",)],
    ),
    "product_oil_ingredients.csv": (
        [
            Col("product_id", True, "int", ref=("products.csv", "product_id")),
            Col("oil_type", True, "code", OIL_TYPES),
            Col("ingredient_id", True, "int", ref=("ingredient_oil_types.csv", "ingredient_id")),
            Col("raw_ingredient_name", True),
        ],
        [("product_id", "ingredient_id")],
    ),
    "profile_options.csv": (
        [
            Col("field", True, "code", ("skin_type", "sensitivity", "skin_concerns")),
            Col("code", True),
            Col("label", True),
            Col("order", kind="int"),
        ],
        [("field", "code")],
    ),
}

# 다른 파일을 가리키는 파일은 가리켜지는 파일 뒤에 검사한다 (번호 모으기 때문).
ORDER = [
    "sources.csv", "products.csv", "ingredients.csv", "product_ingredients.csv", "functions.csv",
    "functional_claims.csv", "ingredient_functions.csv", "product_general_tags.csv",
    "allergens.csv", "product_allergens.csv", "ingredient_oil_types.csv", "product_oil_ingredients.csv",
    "profile_options.csv",
]


# ── 결과 ───────────────────────────────────────────────────────────────────
@dataclass
class Report:
    errors: dict[tuple[str, str], list[str]] = field(default_factory=lambda: defaultdict(list))
    warnings: dict[tuple[str, str], list[str]] = field(default_factory=lambda: defaultdict(list))
    rows: dict[str, int] = field(default_factory=dict)  # 파일 → 검사한 줄 수 (없는 파일은 빠짐)

    def error(self, file: str, problem: str, where: str = "") -> None:
        self.errors[(file, problem)].append(where)

    def warn(self, file: str, problem: str, where: str = "") -> None:
        self.warnings[(file, problem)].append(where)

    @property
    def ok(self) -> bool:
        return not self.errors

    def error_count(self) -> int:
        return sum(len(v) for v in self.errors.values())

    def warning_count(self) -> int:
        return sum(len(v) for v in self.warnings.values())

    def text(self) -> str:
        lines: list[str] = []
        for title, group in (("❌ 오류 (고쳐야 DB를 만들 수 있어요)", self.errors),
                             ("⚠️ 확인 필요 (DB는 만들어져요)", self.warnings)):
            if not group:
                continue
            lines.append(title)
            for (file, problem), wheres in group.items():
                shown = [w for w in wheres[:SHOW_PER_PROBLEM] if w]
                more = len(wheres) - SHOW_PER_PROBLEM
                tail = f" … 외 {more}곳" if more > 0 else ""
                count = f" ({len(wheres)}곳)" if len(wheres) > 1 else ""
                lines.append(f"  - {file}: {problem}{count}")
                if shown:
                    lines.append(f"      위치: {', '.join(shown)}{tail}")
        return "\n".join(lines)


# ── 검사 ───────────────────────────────────────────────────────────────────
def _read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    # utf-8-sig: 엑셀 "CSV UTF-8"이 붙이는 BOM을 떼고 읽는다.
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        header = [(h or "").strip() for h in (reader.fieldnames or [])]
        rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items() if k is not None} for r in reader]
    return header, rows


def _check_header(report: Report, file: str, header: list[str], cols: list[Col]) -> None:
    expected = [c.name for c in cols]
    missing = [n for n in expected if n not in header]
    extra = [n for n in header if n not in expected]
    if missing:
        report.error(file, f"첫 줄에 이 열이 없어요: {', '.join(missing)} (데이터 약속 3장의 열 이름 그대로)")
    if extra:
        report.warn(file, f"약속에 없는 열이 있어요: {', '.join(extra)} (DB에는 넣지 않아요)")
    if not missing and [h for h in header if h in expected] != expected:
        report.warn(file, f"열 순서가 약속과 달라요. 약속 순서: {', '.join(expected)}")


def _check_value(report: Report, file: str, where: str, col: Col, value: str) -> None:
    if value == "":
        if col.required:
            report.error(file, f"'{col.name}'은 꼭 있어야 하는데 비어 있어요", where)
        return
    if value.lower() in EMPTY_WORDS:
        report.error(file, f"'{col.name}'에 '{value}'가 있어요. 값이 없으면 빈칸으로 두세요", where)
        return
    if col.kind == "int" and not re.fullmatch(r"-?\d+", value):
        report.error(file, f"'{col.name}'은 숫자(정수)여야 해요", f"{where} '{value}'")
    elif col.kind == "date" and not DATE_RE.match(value):
        report.error(file, f"'{col.name}'은 날짜 YYYY-MM-DD 모양이어야 해요 (예: 2026-12-08)", f"{where} '{value}'")
    elif col.kind == "bool" and value.lower() not in TRUE_FALSE:
        report.error(file, f"'{col.name}'은 true 또는 false여야 해요", f"{where} '{value}'")
    elif col.kind == "url" and not value.startswith(("http://", "https://")):
        report.error(file, f"'{col.name}'은 http:// 또는 https://로 시작하는 주소여야 해요", f"{where} '{value[:30]}'")
    elif col.kind == "code" and value not in col.codes:
        report.error(file, f"'{col.name}'은 정해진 코드만 써요: {' / '.join(col.codes)} (공통규칙 1.5)",
                     f"{where} '{value}'")


def check(seed_dir: Path = SEED_DIR, taxonomy_version: str | None = None) -> Report:
    """seed_dir의 CSV를 검사해 Report를 돌려준다. 없는 파일은 건너뛴다."""
    if taxonomy_version is None:
        sys.path.insert(0, str(BASE_DIR))
        from backend.config import TAXONOMY_VERSION as taxonomy_version  # noqa: N811

    report = Report()
    keys: dict[tuple[str, str], set[str]] = {}  # (파일, 열) → 그 파일에 있는 값들 (번호 연결 검사용)
    data: dict[str, list[dict[str, str]]] = {}

    for file in ORDER:
        path = seed_dir / file
        if not path.exists():
            continue
        cols, uniques = SPECS[file]
        header, rows = _read(path)
        report.rows[file] = len(rows)
        data[file] = rows
        _check_header(report, file, header, cols)
        present = [c for c in cols if c.name in header]

        seen: dict[tuple[str, ...], dict[tuple[str, ...], int]] = {u: {} for u in uniques}
        for line_no, row in enumerate(rows, start=2):  # 1번째 줄은 열 이름
            where = f"{line_no}번째 줄"
            for col in present:
                value = row.get(col.name, "")
                _check_value(report, file, where, col, value)
                if col.ref and value and col.ref[0] in data:
                    if col.ref not in keys:
                        keys[col.ref] = {r.get(col.ref[1], "") for r in data[col.ref[0]]}
                    if value not in keys[col.ref]:
                        report.error(file, f"'{col.name}' 번호가 {col.ref[0]}에 없어요", f"{where} '{value}'")
            for u in uniques:
                if not all(n in header for n in u):
                    continue
                key = tuple(row.get(n, "") for n in u)
                if any(k == "" for k in key):
                    continue
                if key in seen[u]:
                    report.error(file, f"같은 {'+'.join(u)}가 두 번 있어요",
                                 f"{where} '{'/'.join(key)}' ({seen[u][key]}번째 줄과 같음)")
                else:
                    seen[u][key] = line_no

    _extra_checks(report, data, taxonomy_version)
    return report


def _extra_checks(report: Report, data: dict[str, list[dict[str, str]]], taxonomy_version: str) -> None:
    """열 하나로는 볼 수 없는, 데이터 약속의 규칙들."""
    products = {r.get("product_id", ""): r for r in data.get("products.csv", [])}

    # 3-1: 기능성 확인을 못 한 제품(unconfirmed)은 확인 날짜가 빈칸
    for line_no, r in enumerate(data.get("products.csv", []), start=2):
        if r.get("functional_check_status") == "unconfirmed" and r.get("functional_checked_at"):
            report.warn("products.csv", "기능성 확인 못 함(unconfirmed)인데 확인 날짜가 있어요 (약속 3-1: 빈칸)",
                        f"{line_no}번째 줄")

    # 3-3: ingredient_id가 빈칸이면 unconfirmed, 제품 대조용 goods_no가 products.csv와 같아야 함
    for line_no, r in enumerate(data.get("product_ingredients.csv", []), start=2):
        where = f"{line_no}번째 줄"
        if not r.get("ingredient_id") and r.get("mapping_status") == "mapped":
            report.error("product_ingredients.csv", "ingredient_id가 빈칸이면 mapping_status는 unconfirmed여야 해요 (약속 3-3)",
                         where)
        p = products.get(r.get("product_id", ""))
        if p and r.get("goods_no") and p.get("goods_no") != r.get("goods_no"):
            report.error("product_ingredients.csv", "goods_no가 products.csv의 같은 product_id와 달라요 (제품이 섞였을 수 있음)",
                         f"{where} '{r.get('product_id')}'")
        if re.fullmatch(r"-?\d+", r.get("ingredient_order", "")) and int(r["ingredient_order"]) < 1:
            report.error("product_ingredients.csv", "ingredient_order는 1부터 세요", where)

    # 3-4: 기능성 표는 registered 제품만, taxonomy_version은 config.py와 같게 (공통규칙 1.6)
    wrong_versions: dict[str, int] = defaultdict(int)
    for line_no, r in enumerate(data.get("functional_claims.csv", []), start=2):
        p = products.get(r.get("product_id", ""))
        if p and p.get("functional_check_status") != "registered":
            report.error("functional_claims.csv",
                         "기능성 표에는 functional_check_status가 registered인 제품만 넣어요 (약속 3-4)",
                         f"{line_no}번째 줄 '{r.get('product_id')}'")
        v = r.get("taxonomy_version", "")
        if v and v != taxonomy_version:
            wrong_versions[v] += 1
    for v, n in wrong_versions.items():
        report.warn("functional_claims.csv",
                    f"taxonomy_version이 '{v}'인 줄이 {n}개예요. backend/config.py는 '{taxonomy_version}'이라 같게 맞춰요 (공통규칙 1.6)")
    # 3-9·3-10: 태그 B는 GT 태그만, 제품별 줄은 그 성분·태그가 3-9에 있고 그 제품 전성분에 그 원문 이름으로 있어야 함
    for file in ("ingredient_functions.csv", "product_general_tags.csv"):
        for line_no, r in enumerate(data.get(file, []), start=2):
            if r.get("function_id", "").startswith("FT"):
                report.error(file, "태그 B 파일에는 GT01~GT05만 넣어요 (FT는 functional_claims.csv, 약속 3-9·3-10)",
                             f"{line_no}번째 줄 '{r.get('function_id')}'")
    if "product_general_tags.csv" in data:
        pairs = {(r.get("ingredient_id", ""), r.get("function_id", "")) for r in data.get("ingredient_functions.csv", [])}
        names: dict[tuple[str, str], set[str]] = defaultdict(set)
        for r in data.get("product_ingredients.csv", []):
            names[(r.get("product_id", ""), r.get("ingredient_id", ""))].add(r.get("raw_ingredient_name", ""))
        for line_no, r in enumerate(data["product_general_tags.csv"], start=2):
            where = f"{line_no}번째 줄 '{r.get('product_id')}/{r.get('function_id')}/{r.get('ingredient_id')}'"
            if (r.get("ingredient_id", ""), r.get("function_id", "")) not in pairs:
                report.error("product_general_tags.csv",
                             "이 성분·태그 짝이 ingredient_functions.csv에 없어요 (약속 3-10)", where)
            got = names.get((r.get("product_id", ""), r.get("ingredient_id", "")))
            if "product_ingredients.csv" in data and (not got or r.get("raw_ingredient_name", "") not in got):
                report.error("product_general_tags.csv",
                             "이 제품 전성분(product_ingredients.csv)에 이 성분이 이 원문 이름으로 없어요 (약속 3-10)", where)

    # 3-12: 제품별 오일류 줄은 종류가 3-11과 같고, 그 제품 전성분에 그 원문 이름으로 있어야 함
    if "product_oil_ingredients.csv" in data:
        oil_types = {r.get("ingredient_id", ""): r.get("oil_type", "") for r in data.get("ingredient_oil_types.csv", [])}
        oil_names: dict[tuple[str, str], set[str]] = defaultdict(set)
        for r in data.get("product_ingredients.csv", []):
            oil_names[(r.get("product_id", ""), r.get("ingredient_id", ""))].add(r.get("raw_ingredient_name", ""))
        for line_no, r in enumerate(data["product_oil_ingredients.csv"], start=2):
            where = f"{line_no}번째 줄 '{r.get('product_id')}/{r.get('ingredient_id')}'"
            want = oil_types.get(r.get("ingredient_id", ""))
            if want and r.get("oil_type") and r.get("oil_type") != want:
                report.error("product_oil_ingredients.csv",
                             "oil_type이 ingredient_oil_types.csv의 같은 성분과 달라요 (약속 3-12)", f"{where} '{want}'")
            got = oil_names.get((r.get("product_id", ""), r.get("ingredient_id", "")))
            if "product_ingredients.csv" in data and (not got or r.get("raw_ingredient_name", "") not in got):
                report.error("product_oil_ingredients.csv",
                             "이 제품 전성분(product_ingredients.csv)에 이 성분이 이 원문 이름으로 없어요 (약속 3-12)", where)

    for line_no, r in enumerate(data.get("functions.csv", []), start=2):
        v = r.get("taxonomy_version", "")
        if v and v != taxonomy_version:
            report.warn("functions.csv", f"taxonomy_version이 config.py('{taxonomy_version}')와 달라요",
                        f"{line_no}번째 줄 '{v}'")


def main(argv: list[str] | None = None) -> int:
    """돌려주는 값: 0 통과, 1 ❌ 오류 있음, 3 검사 자체를 못 함 (pre-push 훅은 1일 때만 푸시를 막는다)."""
    argv = sys.argv[1:] if argv is None else argv
    seed_dir = Path(argv[0]) if argv else SEED_DIR  # 폴더를 주면 그 폴더를 검사 (훅이 푸시할 커밋의 seed를 꺼내서 줌)
    try:
        report = check(seed_dir)
    except Exception as e:  # noqa: BLE001 — 검사 프로그램 문제로 팀원이 영문도 모르고 막히지 않게
        print(f"⚠️ seed 검사를 하지 못했어요: {type(e).__name__}: {e}")
        print("   가상환경을 켜고 python data/scripts/check_seed.py 를 직접 실행해 보세요.")
        return 3
    print(f"🔎 data/seed 검사: 파일 {len(report.rows)}개, {sum(report.rows.values())}줄")
    if report.errors or report.warnings:
        print(report.text())
    if report.ok:
        extra = f" (확인 필요 {report.warning_count()}곳)" if report.warnings else ""
        print(f"✅ 오류 없음{extra}. python data/scripts/build_db.py로 DB를 만들 수 있어요.")
        return 0
    print(f"❌ 오류 {report.error_count()}곳. 위 위치를 고친 뒤 다시 실행해 주세요.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
