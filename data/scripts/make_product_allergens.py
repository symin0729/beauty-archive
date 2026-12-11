"""product_allergens.csv 만들기 (데이터 약속 3-7·4-4, M 할 일 카드 2-1). 관리: M

실행 (저장소 맨 위 폴더에서, 가상환경을 켠 상태로):
    python data/scripts/make_product_allergens.py

DB를 만들 때(build_db.py)도 products.csv·allergens.csv가 있으면 이 스크립트를 먼저 돌려
product_allergens.csv를 새로 만든다. 그래서 J가 제품을 바꿔도 알레르기 목록이 옛것으로 남지 않는다.

규칙
1. products.csv의 ingredients_raw를 성분 하나씩 나눈다 (4-1: 숫자 사이·괄호 안 쉼표는 안 나눔, 첫 옵션만).
2. 성분마다 끝의 함량 괄호와 표시 기호(*, +)를 뗀다 (4-4). 예: 리날룰(0.01%) → 리날룰
3. allergens.csv의 match_names('|' 구분) 중 하나와 **이름 전체가 정확히 같을 때만** 찾은 것으로 본다.
   일부만 같으면 아니다 (신남알 ↛ 헥실신남알).
4. 찾은 것만 적는다. 못 찾은 것을 "없음"으로 적지 않는다.
   한 제품에서 같은 알레르기 성분이 두 번 나오면 처음 것 하나만 적는다.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

from backend.features.products.ingredient_text import split_ingredients, strip_marks  # noqa: E402

SEED_DIR = BASE_DIR / "data" / "seed"
OUTPUT_NAME = "product_allergens.csv"
COLUMNS = ["product_id", "allergen_id", "raw_ingredient_name"]


def _read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_match_table(allergens: list[dict]) -> dict[str, int]:
    """대조용 이름 → allergen_id. 한 이름이 두 성분에 걸리면 데이터 오류로 멈춘다."""
    table: dict[str, int] = {}
    for row in allergens:
        aid = int(row["allergen_id"])
        names = {row["allergen_name"].strip()} | {
            n.strip() for n in (row.get("match_names") or "").split("|") if n.strip()
        }
        for name in names:
            if name in table and table[name] != aid:
                raise ValueError(f"allergens.csv: '{name}'이(가) {table[name]}번과 {aid}번 두 곳에 있어요.")
            table[name] = aid
    return table


def match_product(ingredients_raw: str | None, table: dict[str, int]) -> list[tuple[int, str]]:
    """제품 하나의 (allergen_id, 원문 이름) 목록. 전성분 순서대로."""
    found: list[tuple[int, str]] = []
    seen: set[int] = set()
    for raw_name in split_ingredients(ingredients_raw):
        aid = table.get(strip_marks(raw_name))
        if aid is not None and aid not in seen:
            seen.add(aid)
            found.append((aid, raw_name))
    return found


def make(seed_dir: Path = SEED_DIR) -> int | None:
    """seed_dir/product_allergens.csv를 새로 만든다. 줄 수를 돌려준다. 입력 파일이 없으면 None."""
    products_path = seed_dir / "products.csv"
    allergens_path = seed_dir / "allergens.csv"
    if not (products_path.exists() and allergens_path.exists()):
        return None
    table = load_match_table(_read(allergens_path))
    rows = []
    for product in _read(products_path):
        for aid, raw_name in match_product(product.get("ingredients_raw"), table):
            rows.append({"product_id": int(product["product_id"]), "allergen_id": aid, "raw_ingredient_name": raw_name})
    rows.sort(key=lambda r: (r["product_id"], r["allergen_id"]))
    with (seed_dir / OUTPUT_NAME).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    count = make()
    if count is None:
        print("data/seed/에 products.csv와 allergens.csv가 모두 있어야 만들 수 있어요.")
        sys.exit(1)
    print(f"✅ data/seed/{OUTPUT_NAME} 만들었어요: {count}줄")


if __name__ == "__main__":
    main()
