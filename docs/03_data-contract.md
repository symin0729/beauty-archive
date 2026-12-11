# 뷰티 아카이브 데이터 약속

> 문서 버전: v0.7 · 관리: J (데이터) · 작성: 2026-12-10 · 초안 작성: M · v0.6 작성: J (2026-12-11) · v0.7 반영: M (J 동의, 2026-12-11)
> 근거: 데이터 담당 회신 (2026-12-10, 기획 폴더 `03_데이터/데이터담당_확인요청_피드백.md`), 기준 데이터 v8 (2026-12-10)
> 함께 볼 문서: [`docs/01_공통규칙.md`](01_공통규칙.md) 2장(데이터 규칙)·1.5(코드값)·부록 B(데이터 모델) · [`docs/02_api-spec.md`](02_api-spec.md)
>
> **표시**: ❓ 아직 확인 필요 · ⏸ 보류(트랙 B) · 🔶 M에게 알릴 변경

데이터 담당(J)이 만드는 파일과 서비스가 DB에 넣는 파일의 **모양을 맞추는 약속**입니다. **J는 저장소 밖(엑셀 등)에서 데이터를 만들고, 이 문서 3장 모양 그대로 CSV로 저장해 `data/seed/`에 넣습니다** (2026-12-11 확정). 변환 스크립트는 저장소에 넣지 않습니다. 백엔드(M)는 이 모양을 보고 `backend/common/schema.sql`을 만듭니다.

---

## 1. 데이터 흐름 (2026-12-11 확정)

```text
J (저장소 밖, 엑셀 등)                         저장소                                       각자 컴퓨터
───────────────────────                       ──────                                       ──────────
기준 데이터·성분 사전·제품-성분 연결  →  3장 모양 CSV로 저장  →  data/seed/*.csv  →  PR  →  build_db.py  →  DB
                                         (CSV UTF-8, 열 이름·순서 고정)                    (검사 + DB 만들기)
```

- **J가 할 일**: 엑셀에서 3장의 열 이름·순서·코드값대로 표를 만들고 **"CSV UTF-8"**로 저장해 `data/seed/`에 넣은 뒤 PR. 4장 규칙(전성분 나누기, 매핑, 상태 바꾸기)은 엑셀에서 만들 때 지킵니다.
- **`data/raw/`**: 선택입니다. 받은 원본을 **고치지 않은 그대로** 남기고 싶을 때만 넣습니다 (파일 이름 앞에 날짜, 예: `2026-12-10_beauty_archive_master_v8.xlsx`). DB에는 들어가지 않습니다. J의 작업용 엑셀(고친 파일)은 넣지 않고 저장소 밖에 둡니다 (공통규칙 2.1).
- **검사**: `build_db.py`(M)가 DB를 만들기 전에 열 이름·순서, 필수 값, 코드값(공통규칙 1.5), 번호 연결(`product_id` 등)을 검사하고, 틀린 줄을 알려 줍니다. J는 PR 전에 AI에게 검사를 부탁할 수도 있습니다 (`docs/team/J_데이터.md`).
- 🔶 **예외: `product_allergens.csv`는 M이 스크립트로 만듭니다** (3-7). 제품 전성분과 25개 이름을 정확히 일치하는지 하나하나 비교하는 일이라 엑셀 손작업은 틀리기 쉽습니다. J는 `products.csv`와 `allergens.csv`만 넣습니다.
- DB 파일은 Git에 올리지 않습니다. 팀원 각자 `python data/scripts/build_db.py`로 seed에서 DB를 만듭니다 (공통규칙 2.1). 그래서 seed CSV를 바꾸면 J는 작업 기록에 **"모두: DB 다시 만들기"**를 적습니다.
- 서비스는 실행 중에 외부 API나 raw 파일을 읽지 않고 DB만 읽습니다 (공통규칙 1.2).

---

## 2. J가 만드는 데이터 (2026-12-11 확정)

| # | 무엇 | 파일 | 상태 |
|---|---|---|---|
| R1 | **기준 데이터**: 올리브영 단품 제품 **1,691개**, 기능성 확인 상태 포함 | 원본 `data/raw/2026-12-10_beauty_archive_master_v8.xlsx` → `products.csv`, `functional_claims.csv` | ✅ 확정 |
| R2 | **성분 사전**: 표준 성분 **2,746개** (KCIA 성분사전 기준, 전 제품의 성분) | `ingredients.csv` | ✅ 확정 |
| R3 | **제품-성분 연결** | `product_ingredients.csv` | ✅ 확정: **전 제품분**(1,682개, 전성분이 있는 제품 전부)을 seed에 넣음 (12-11 변경, 처음에는 약 50개 먼저였음) |
| R4 | **알레르기 유발 성분 목록**: 25개 | `allergens.csv` | ✅ 확정 (이름은 3-6) |
| – | 출처 목록 | `sources.csv` | ✅ 확정 (3-5) |

- `제목 없는 스프레드시트.xlsx`, `mvp_v4(기능성_400개).xlsx`, `oliveyoung_functional_integrated.xlsx`(626개)는 **최종본이 아니라 쓰지 않습니다.**
- "후보" 3개 같은 예전 파일의 값은 기준 데이터에서 쓰지 않습니다.
- ⏸ 트랙 B 데이터(제품별 태그 2,696줄, 핵심 성분 16개)는 J가 저장소 밖에 보관합니다. 공통규칙 7장 "트랙 B 새 방식"이 정해지면 이 문서에 파일 약속을 추가하고 `data/seed/`에 넣습니다.

---

> **J의 데이터가 이 약속과 안 맞을 때**: 내 데이터를 고칠지(가), 이 약속을 고칠지(나), 팀이 정할지(다) 정리하는 방법은 [`docs/team/J_데이터.md`](team/J_데이터.md) 3장에 있습니다. 이 문서는 J가 원본 관리자라서 "나"는 J가 직접 고치고 M에게 알립니다.

## 3. seed 파일 약속

**공통 형식**

| 항목 | 규칙 |
|---|---|
| 파일 형식 | CSV, UTF-8 (엑셀에서는 "CSV UTF-8"로 저장) |
| 첫 줄 | 아래 표의 열 이름 그대로. **열 이름과 순서를 바꾸지 않음** |
| 빈 값 | 빈칸 (`NULL`, `-`, `없음` 같은 글자를 쓰지 않음) |
| 참/거짓 | `true` / `false` |
| 날짜 | `YYYY-MM-DD` (예: `2026-12-08`) |
| 한 칸에 여러 값 | `\|`로 구분 (예: 별칭 `나이아신아미드\|니코틴아마이드`) |
| 코드값 | 공통규칙 1.5의 영어 코드만 (한글 값 금지) |

### 3-1. `products.csv` — 제품 (부록 B `Product`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `product_id` | 예 | 정수 | **기준 데이터 번호 그대로** (1~1935, 빈 번호 있음). 다시 매기지 않음. 제품이 늘어도 기존 번호는 유지하고 새 제품만 뒤에 붙임. `원본_product_id`(101부터)와 다른 번호 |
| `goods_no` | 예 | 문자 | 올리브영 상품번호. 다른 파일과 제품을 대조할 때 씀 |
| `product_name` | 예 | 문자 | 제품명 |
| `brand` | 예 | 문자 | 브랜드 |
| `category` | 예 | 문자 | 5종: `cleanser`, `toner`, `ampoule`, `lotion/cream`, `suncare`. 합치거나 바꾸지 않음 |
| `volume` | 아니오 | 문자 | 용량 (예: `240ml`) |
| `image_url` | 아니오 | URL | 제품 사진. 없으면 빈칸 (화면은 기본 이미지) |
| `ingredients_raw` | 아니오 | 문자 | 전성분 원문 한 줄 그대로. 없으면 빈칸. 옵션 상품은 첫 옵션의 전성분 (4-1) |
| `functional_check_status` | 예 | 코드 | `registered` / `not_registered` / `unconfirmed` (공통규칙 1.5, 4-3) |
| `functional_checked_at` | 아니오 | 날짜 | 식약처 대조 기준일 `2026-12-08`. `unconfirmed`는 빈칸 |
| `verification_status` | 예 | 코드 | `verified` / `partially_verified` / `unverifiable` / `manual_review`. 정하는 규칙은 4-6 |
| `source_id` | 아니오 | 정수 | `sources.csv`의 출처 번호. 제품 정보는 모두 `4` (올리브영) |
| `product_version` | 아니오 | 문자 | 데이터 확인 시점 (현재 `2026-12-10`) |

### 3-2. `ingredients.csv` — 성분 사전 (부록 B `Ingredient`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `ingredient_id` | 예 | 정수 | 표준 성분 번호. 성분 사전 코드 `ING_0001`의 숫자 부분 (`1`). 다시 매기지 않음 (병합된 번호는 비어 있음) |
| `standard_name` | 예 | 문자 | 표준 이름 (한글, KCIA 표준화 명칭) |
| `english_name` | 아니오 | 문자 | **확인된 것만.** 모르면 빈칸 |
| `aliases` | 아니오 | 문자 (`\|` 구분) | 같은 성분의 다른 표기 |
| `cas_no` | 아니오 | 문자 | **확인된 것만.** 모르면 빈칸 (현재 모두 빈칸) |

- 성분 사전은 제품과 관계없이 **전체(2,746개)**를 넣습니다. `product_ingredients.csv`가 일부 제품분이어도 같습니다.

### 3-3. `product_ingredients.csv` — 제품-성분 연결 (부록 B `Product_Ingredient`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `product_id` | 예 | 정수 | 3-1의 번호 |
| `goods_no` | 예 | 문자 | 제품 대조용 |
| `ingredient_order` | 예 | 정수 | 전성분 안에서 몇 번째인지 (1부터) |
| `raw_ingredient_name` | 예 | 문자 | 전성분 원문에 적힌 그대로 (예: `글라이콜릭애씨드(7%)`) |
| `ingredient_id` | 아니오 | 정수 | 3-2의 번호. **매핑 실패면 빈칸** |
| `mapping_status` | 예 | 코드 | `mapped` / `unconfirmed`. `ingredient_id`가 빈칸이면 반드시 `unconfirmed` |

- seed에는 **전 제품분**을 넣습니다 (12-11 변경). `unconfirmed` 성분이 있는 제품은 분석하면 `partial`로 나오는 것이 정상입니다 (공통규칙 2.3).

### 3-4. `functional_claims.csv` — 트랙 A 기능성 (부록 B `Functional_Cosmetics_Claim`)

`functional_check_status = registered`이고 **식약처 효능 원문이 있는 제품만**, **기능 하나에 한 줄** (공통규칙 2.5).

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `product_id` | 예 | 정수 | |
| `functional_category_id` | 예 | 코드 | `FT01` 미백 ~ `FT05` 피부장벽 기능 회복·가려움 개선 |
| `api_efficacy_text` | 예 | 문자 | 식약처 효능 문구 **원문 그대로**. 제품의 원문 전체를 그 제품의 기능 줄마다 똑같이 넣음 (원문을 기능별로 자르지 않음) |
| `registration_status` | 아니오 | 코드 | `reported` / `reviewed` / `reported_and_reviewed`. 보고·심사 구분을 확인하지 못한 제품(원본 `심사/보고(판매처확인)`)은 빈칸 ❓ (6장 #9) |
| `active_ingredient` | 아니오 | 문자 (`\|` 구분) | 그 기능의 기능성 인정 성분 |
| `is_estimated` | 예 | 참/거짓 | 인정 성분을 전성분과 고시 성분 대조로 **추정**했으면 `true` (원본 `근거_수준`에 `(e) 성분 매칭 추정`이 있으면 `true`) |
| `source_id` | 아니오 | 정수 | 식약처 품목과 맞춰 확인 `1`, 판매처 고시로 확인 `4` |
| `mapping_status` | 예 | 코드 | 효능 문구 → FT 태그 매핑 상태 (`mapped` / `unconfirmed`) |
| `verification_status` | 예 | 코드 | `not_reviewed` / `in_review` / `verified` / `rejected`. 현재 모두 `not_reviewed` |
| `reviewed_at` | 아니오 | 날짜 | |
| `taxonomy_version` | 예 | 문자 | 태그 체계 버전 (`backend/config.py`와 같게). 현재 `2026-12-10` ❓ (6장 #10) |

### 3-5. `sources.csv` — 출처 (부록 B `Evidence_Source`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `source_id` | 예 | 정수 | |
| `source_name` | 예 | 문자 | 예: `식약처 기능성화장품 보고품목` |
| `source_url` | 아니오 | URL | **없으면 빈칸** |
| `source_type` | 예 | 코드 | `mfds_api` / `mfds_notice` / `retailer_page` / `brand_page` / ⏸ `literature` / `manual` |
| `publication_date` | 아니오 | 날짜 | |
| `accessed_at` | 아니오 | 날짜 | 없으면 빈칸. 식약처 대조 기준일은 `2026-12-08` |
| `notes` | 아니오 | 문자 | |

**현재 출처 번호**

| source_id | 출처 | source_type | 쓰는 곳 |
|---|---|---|---|
| 1 | 식약처 기능성화장품 보고·심사 품목 (공공데이터 API, 2026-12-08) | `mfds_api` | `functional_claims` |
| 2 | 식약처 고시 제2025-89호 「기능성화장품 기준 및 시험방법」 | `mfds_notice` | 기능성 인정 성분 근거 |
| 3 | 식약처 고시 알레르기 유발성분 25종 | `mfds_notice` | `allergens` |
| 4 | 올리브영 상품 페이지 | `retailer_page` | `products`, 판매처 고시로 확인한 `functional_claims` |
| 5 | 카카오 선물하기 상품정보 제공고시 | `retailer_page` | 기능성 표기 재확인 |
| 6 | 브랜드 공식몰 상품정보 제공고시 | `brand_page` | 기능성 표기 재확인 |
| 7 | 대한화장품협회(KCIA) 성분사전 | `manual` (임시) ❓ (6장 #11) | `ingredients` |
| 8 | 성분 효능 문헌 (CIR·PubMed·DOI) | ⏸ `literature` | 트랙 B (보류) |

### 3-6. `allergens.csv` — 알레르기 유발 성분 (부록 B `Allergen`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `allergen_id` | 예 | 정수 | 1~25 |
| `allergen_name` | 예 | 문자 | 고시에 적힌 이름 그대로 (예: `아밀신남알`, `시트로넬롤`, `알파-이소메칠이오논`) |
| `match_names` | 예 | 문자 (`\|` 구분) | 🔶 **v0.6 추가.** 전성분과 대조할 이름들. `allergen_name` + 제품 전성분에 쓰이는 표준 표기 (예: `시트로넬롤\|시트로넬올`) |
| `source_id` | 예 | 정수 | `3` (`source_type = mfds_notice`) |

- `ingredient_id`와는 연결하지 않습니다 (데이터 담당 회신).
- **`match_names`가 필요한 이유**: 고시는 옛 표기(`시트로넬롤`, `이소유제놀`, `알파-이소메칠이오논`)를 쓰고, 제품 전성분은 KCIA 표준 표기(`시트로넬올`, `아이소유제놀`, `알파-아이소메틸아이오논`)를 씁니다. 고시 이름으로만 정확히 대조하면 실제로 적혀 있는 성분을 놓칩니다 (예: `시트로넬올` 106개 제품, `알파-아이소메틸아이오논` 26개 제품).
- 다른 표기가 있는 성분: 이소유제놀, 아니스에탄올, 부틸페닐메틸프로피오날, 시트로넬롤, 메칠2-옥티노에이트, 알파-이소메칠이오논

### 3-7. `product_allergens.csv` — 제품별 알레르기 유발 성분 (부록 B `Product_Allergen`)

🔶 **J가 만드는 파일이 아니라 M이 스크립트(`data/scripts/`)로 만듭니다** (1장 예외). `products.csv`의 `ingredients_raw`를 4-1 규칙으로 나누고, 4-4 규칙으로 `allergens.csv`의 `match_names`와 비교해 일치하는 것만 적습니다.

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `product_id` | 예 | 정수 | |
| `allergen_id` | 예 | 정수 | |
| `raw_ingredient_name` | 예 | 문자 | 전성분에서 찾은 원문 이름 |

### 3-8. 개발팀이 만드는 seed

| 파일 | 내용 | 근거 |
|---|---|---|
| `functions.csv` | 트랙 A 태그 사전 `FT01`~`FT05` (`function_id`, `function_name`, `definition`, `taxonomy_version`) | 공통규칙 1.5 |
| `profile_options.csv` | 프로필 선택지와 한글 라벨 (`field`, `code`, `label`, `order`): 피부 타입 4종, 민감도 3단계, 피부 고민 8개 + 기타 | 공통규칙 1.5 |

- 루틴(`User_Routine_Item`), 닉네임 등 사용자 데이터는 seed에 넣지 않습니다 (공통규칙 2.1).

---

## 4. 엑셀에서 만들 때 지킬 규칙 (J)

### 4-1. 전성분 나누기

- 쉼표로 **단순하게 쪼개지 않습니다.**
  - `1,2-헥산다이올`처럼 숫자 사이의 쉼표는 한 성분입니다.
  - 괄호 안의 쉼표(`5,000ppm`)는 쪼개지 않습니다.
- 원문 이름(`raw_ingredient_name`)은 함량 표기까지 그대로 둡니다 (예: `글라이콜릭애씨드(7%)`).
- 옵션마다 전성분이 다른 상품(`[타입1] … || [타입2] …`, 9개)은 **첫 옵션**의 전성분만 쓰고 `[타입1]` 같은 라벨은 뗍니다. 해당 `product_id`: 820, 926, 1078, 1106, 1113, 1350, 1682, 1836, 1839

### 4-2. 성분 매핑

- 전성분 성분 하나하나를 성분 사전에서 아래 순서로 찾습니다. **후보가 정확히 1개일 때만** 연결합니다.
  1. 표준 이름(`standard_name`)과 똑같은 이름
  2. 다른 표기(`aliases`)와 똑같은 이름
  3. KCIA 옛 명칭과 똑같은 이름
  4. 위에서 못 찾으면, 끝의 표시 기호(`*`, `+`)와 함량 괄호(`(5%)`, `(0.01% 미만)`, `(10ppb)` 등)를 떼고 1~3을 다시 찾음
- 이름이 비슷해도 다른 성분은 합치지 않습니다 (`알부틴` ≠ `알파-알부틴`).
- 매핑 실패와 후보가 2개 이상인 경우는 `ingredient_id` 빈칸 + `unconfirmed`. 추측해서 채우지 않습니다.
- 현재 결과(전 제품): 62,689줄 중 62,391줄 연결 (99.5%), `unconfirmed` 298줄

### 4-3. 기능성 확인 상태

| 원본 (`기능성_여부` / `기능성_구분`) | `functional_check_status` | 건수 |
|---|---|---|
| `Y` (보고·심사·보고+심사·심사/보고(판매처확인)) | `registered` | 962 |
| `N` / `해당없음` | `not_registered` | 603 |
| `N` / `미조회` | `unconfirmed` | 126 |

- `unconfirmed`를 `not_registered`로 바꾸지 않습니다. `기능성_여부`가 `N`이어도 `미조회`면 `unconfirmed`입니다.
- 예전에 알려진 사례(`product_id` 62번 `N`)는 v8에서 `해당없음`으로 확인되어 `not_registered`입니다.
- 새로 추가되는 제품 중 아직 조회하지 않은 것은 `unconfirmed`로 들어옵니다.

### 4-4. 알레르기 유발 성분 대조 → `product_allergens.csv` (M의 스크립트)

- 4-1 규칙으로 나눈 성분 하나하나를 `allergens.csv`의 `match_names`와 비교합니다.
- **이름 전체가 정확히 같을 때만** 찾은 것으로 봅니다. 일부만 같으면 아닙니다 (`신남알` ↛ `헥실신남알`).
- **함량 표기 괄호와 끝의 표시 기호(`*`, `+`)는 떼고 비교합니다** (2026-12-11 J 결정, 4-2와 같은 규칙). 예: `리날룰(0.01%)` → `리날룰`
- 찾지 못했다고 "들어 있지 않음"으로 기록하지 않습니다. `product_allergens.csv`에 줄이 없을 뿐입니다 (일정 함량 이하는 표기되지 않을 수 있음).

### 4-5. ~~12/15 시연용 제품 고르기~~ (12-11 삭제)

전 제품분을 넣기로 바꿔서(2장 R3) 제품을 고르지 않습니다. 모든 seed 파일은 **전체**를 넣습니다. 절 번호는 다른 곳에서 가리키므로 그대로 둡니다.

### 4-6. 제품 검수 상태 `verification_status` (2026-12-11 J 결정)

위에서부터 먼저 맞는 것을 씁니다.

| 조건 | 값 | 건수 |
|---|---|---|
| 원본 `인간검수_체크리스트`에 남아 있는 제품 (그 제품의 검수 줄이 모두 `확인완료(API)`인 경우는 제외) | `manual_review` | 70 |
| 원본 `data_grade = B_의심` | `manual_review` | 2 |
| 전성분 없음 | `partially_verified` | 0 (전성분 없는 9개는 모두 위 체크리스트에 있음) |
| 그 밖 | `verified` | 1,619 |

- `unverifiable`은 판매 종료 등 확인 자체가 불가능한 제품이 생기면 씁니다 (현재 0).

---

## 5. 기준 데이터 열 → seed 열 대응표 (2026-12-11 확정)

원본: `data/raw/2026-12-10_beauty_archive_master_v8.xlsx`의 `전체_마스터_통합` 시트 (제품), `성분사전` 시트 (성분).

| 원본 열 | seed 열 | 변환 |
|---|---|---|
| `product_id` | `products.product_id` | 그대로 (정수) |
| `goods_no` | `products.goods_no` | 그대로 |
| `name` | `products.product_name` | 그대로 |
| `brand` | `products.brand` | 그대로 |
| `category` | `products.category` | 그대로 (`category_원본`은 쓰지 않음) |
| `volume` | `products.volume` | 그대로 |
| `image_url` | `products.image_url` | `[link removed]` → 빈칸 |
| `ingredients_list` | `products.ingredients_raw` | 4-1 (옵션 상품은 첫 옵션). `raw_ingredients`는 수집 원문이라 쓰지 않음 |
| `기능성_여부` + `기능성_구분` | `products.functional_check_status` | 4-3 |
| (체크리스트·`data_grade`·전성분 유무) | `products.verification_status` | 4-6 |
| `트랙A_태그` (쉼표로 나눔) | `functional_claims.functional_category_id` | `미백`→`FT01`, `주름개선`→`FT02`, `자외선차단`→`FT03`, `여드름`→`FT04`, `피부장벽 기능 회복`→`FT05` |
| `효능_원문` | `functional_claims.api_efficacy_text` | 그대로. 비어 있으면 그 제품은 `functional_claims`에 넣지 않음 |
| `기능성_구분` | `functional_claims.registration_status` | `보고`→`reported`, `심사`→`reviewed`, `보고+심사`→`reported_and_reviewed`, `심사/보고(판매처확인)`→빈칸 |
| `active_tags_basis`의 `[트랙A]` 부분 | `functional_claims.active_ingredient` | `미백=나이아신아마이드; 주름개선=아데노신` → 기능별 성분 |
| `근거_수준` | `functional_claims.is_estimated` | `(e) 성분 매칭 추정` 포함 → `true` |
| `근거_유형` | `functional_claims.source_id` | `판매처 고시…` → `4`, 그 밖 → `1` |
| `성분사전_ID` | `ingredients.ingredient_id` | `ING_0001` → `1` |
| `공식_국문명` | `ingredients.standard_name` | 그대로 |
| `공식_영문명` | `ingredients.english_name` | 그대로 |
| `동일_성분_이명` | `ingredients.aliases` | `, ` → `\|` |
| `ingredients_list` (4-1로 나눔) | `product_ingredients.*` | 4-2 |

- `data_grade`, `data_issue`는 `verification_status`를 정할 때만 씁니다 (4-6).
- 원본의 나머지 열(판정 근거, 수집 이력, 오일프리, 가격, 세부 분류 등)은 seed에 넣지 않고 J의 작업용 엑셀에 보관합니다.

---

## 6. 아직 확인할 것 ❓

| # | 항목 | 누구에게 | 상태 |
|---|---|---|---|
| 1 | ~~최종 기준 데이터 파일과 제품 수~~ | — | ✅ 12-11: `2026-12-10_beauty_archive_master_v8.xlsx`, 제품 **1,691개** (2장) |
| 1-1 | ~~제품을 늘릴 때 기존 `product_id`를 그대로 두나?~~ | — | ✅ 12-11: **그대로 둠.** 새 제품만 뒤에 번호를 붙임 (3-1) |
| 2 | ~~12/15까지 "50개 먼저"가 그대로인가?~~ | — | ✅ 12-11 변경: **아님. 전 제품분을 넣음** (2장 R3, 4-5 삭제) |
| 2-1 | ~~시연용 약 50개 제품 목록~~ | — | ✅ 12-11: 필요 없어짐 (전 제품분) |
| 3 | ~~`verification_status`를 어느 열로 정할지~~ | — | ✅ 12-11: 4-6 |
| 4 | ~~알레르기 대조 때 함량 표기 괄호 처리~~ | — | ✅ 12-11: 떼고 비교 (4-4) |
| 5 | 기능성 취소 품목 전수 확인 결과 (기존 확정분·심사 품목) | 데이터 담당 | ❓ 아직 확인 안 함. 확인하면 `functional_claims.csv`에 반영 |
| 6-1 | ~~데이터 만드는 방식~~ | — | ✅ 12-11 |
| 6 | ~~개발용 DB 관리 방식~~ | — | ✅ 12-10 |
| 7 | ~~카테고리가 5종 말고 더 있는지~~ | — | ✅ 12-11: **5종만 있음** (ampoule 803, toner 343, lotion/cream 245, cleanser 173, suncare 127) |
| 8 | 향료 표기 모양 | M (판정 규칙) | 데이터 확인 결과: 전성분에 `향료` 한 단어로 적힌 제품 462개. **`향료(리모넨, …)` 모양은 없음.** 예외: `향료(0.05%)`로 함량이 붙은 제품 1개(529번), 성분 사전에서 `향료`의 다른 표기로 묶인 `조합향료`·`향로`·`향료료`가 있음. 이 경우를 "향료 표기 있음"으로 볼지는 M이 정함 (공통규칙 2.5.2) |
| 9 | 🔶 `registration_status` 빈칸 4줄(3개 제품, 원본 `심사/보고(판매처확인)`)에 쓸 코드 | M (공통규칙 1.5) | ❓ 코드를 추가할지(예: `unspecified`) 정해 주세요. 그전에는 빈칸 |
| 10 | 🔶 `taxonomy_version` 값 | M (`backend/config.py`) | ❓ 현재 `2026-12-10`. M의 값으로 맞춤 |
| 11 | 🔶 KCIA 성분사전의 `source_type` | M (공통규칙 1.5) | ❓ 맞는 코드가 없어 임시 `manual`. 코드 추가 여부 |
| 12 | 알레르기 25종 이름을 고시 별표 원문과 대조 | 데이터 담당 | ❓ 현재 이름은 식약처 보도자료(고시 제2026-56호 개정) 목록 기준. 별표 원문으로 한 번 더 확인 |

---

## 7. 변경 이력

| 버전 | 날짜 | 내용 | 작성 |
|---|---|---|---|
| v0.7 | 2026-12-11 | **기획 폴더 v0.6을 저장소로 옮김** (앞으로 이 문서가 원본). 성분 연결을 "약 50개 먼저" → **전 제품분**으로 변경: 2장 R3, 3-3, 4-5 삭제, 6장 #2·#2-1 | M (J 동의) |
| v0.6 | 2026-12-11 | **기준 데이터 확정 반영 (J).** 2장 R1~R4 확정(1,691개, 성분 2,746개, 25종). 3-1 `product_id`·`category`·`verification_status` 설명, 3-2 `ingredient_id` 규칙·전체 사전, 3-3 12/15는 약 50개분, 3-4 효능 원문 없는 제품 제외·`registration_status` 필수 → 아니오·`api_efficacy_text` 원문 전체, 3-5 출처 번호 목록, 🔶 3-6 `allergens.csv`에 `match_names` 열 추가, 3-7 대조에 `match_names`. 4-1 옵션 상품, 4-2 매핑 순서, 4-3 건수, 4-4 괄호 떼고 비교, 4-5 시연용 50개 고르는 기준(신설), 4-6 검수 상태 규칙(신설). 5장 대응표 확정. 6장 #1·#1-1·#2·#3·#4·#7 답, #8 데이터 확인 결과, #2-1·#9~#12 추가 | J |
| v0.5 | 2026-12-11 | 데이터 만드는 방식 확정: J가 엑셀에서 seed CSV를 직접 만들어 `data/seed/`에 넣음(변환 스크립트 없음), `data/raw/`는 선택, `build_db.py`가 검사. 4장을 "엑셀에서 만들 때 지킬 규칙"으로, `product_allergens.csv`는 M이 스크립트로(🔶) | M |
| v0.4 | 2026-12-10 | 6장 #6 개발용 DB 관리 방식 확정 (seed CSV로 각자 DB 만들기) | M |
| v0.3 | 2026-12-10 | 화면 인벤토리 v1.0 반영: 6장에 카테고리 5종·향료 표기 확인 추가, 사용자 루틴은 seed가 아님을 명시 | M |
| v0.2 | 2026-12-10 | 기준 데이터 제품 수를 "확정 전(약 1000개로 진행 중)"으로 수정, 6장에 최종 파일·`product_id` 유지·50개 우선 확인 항목 추가 | M |
| v0.1 | 2026-12-10 | 초안 작성 (데이터 담당 회신 기준) | M |
