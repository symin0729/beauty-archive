# 뷰티 아카이브 데이터 약속

> 문서 버전: v0.5 (초안) · 관리: J (데이터) · 작성: 2026-12-10 · 초안 작성: M
> 근거: 데이터 담당 회신 (2026-12-10, 기획 폴더 `03_데이터/데이터담당_확인요청_피드백.md`)
> 함께 볼 문서: [`docs/01_공통규칙.md`](01_공통규칙.md) 2장(데이터 규칙)·1.5(코드값)·부록 B(데이터 모델) · [`docs/02_api-spec.md`](02_api-spec.md)
>
> **표시**: ❓ 아직 확인 필요 · ⏸ 보류(트랙 B)

데이터 담당(J)이 만드는 파일과 서비스가 DB에 넣는 파일의 **모양을 맞추는 약속**입니다. **J는 저장소 밖(엑셀 등)에서 데이터를 만들고, 이 문서 3장 모양 그대로 CSV로 저장해 `data/seed/`에 넣습니다** (2026-12-11 확정). 변환 스크립트는 만들지 않습니다. 백엔드(M)는 이 모양을 보고 `backend/common/schema.sql`을 만듭니다.

---

## 1. 데이터 흐름 (2026-12-11 확정)

```text
J (저장소 밖, 엑셀 등)                         저장소                                       각자 컴퓨터
───────────────────────                       ──────                                       ──────────
기준 데이터·성분 사전·제품-성분 연결  →  3장 모양 CSV로 저장  →  data/seed/*.csv  →  PR  →  build_db.py  →  DB
                                         (CSV UTF-8, 열 이름·순서 고정)                    (검사 + DB 만들기)
```

- **J가 할 일**: 엑셀에서 3장의 열 이름·순서·코드값대로 표를 만들고 **"CSV UTF-8"**로 저장해 `data/seed/`에 넣은 뒤 PR. 4장 규칙(전성분 나누기, 매핑, 상태 바꾸기)은 엑셀에서 만들 때 지킵니다.
- **`data/raw/`**: 선택입니다. 참고용 원본을 남기고 싶을 때만 넣습니다 (파일 이름 앞에 날짜, 예: `2026-12-11_기준데이터.xlsx`). DB에는 들어가지 않습니다.
- **검사**: `build_db.py`(M)가 DB를 만들기 전에 열 이름·순서, 필수 값, 코드값(공통규칙 1.5), 번호 연결(`product_id` 등)을 검사하고, 틀린 줄을 알려 줍니다. J는 PR 전에 AI에게 검사를 부탁할 수도 있습니다 (`docs/team/J_데이터.md`).
- 🔶 **예외: `product_allergens.csv`는 M이 스크립트로 만듭니다** (3-7). 제품 전성분과 25개 이름을 정확히 일치하는지 하나하나 비교하는 일이라 엑셀 손작업은 틀리기 쉽습니다. J는 `products.csv`와 `allergens.csv`만 넣습니다.
- DB 파일은 Git에 올리지 않습니다. 팀원 각자 `python data/scripts/build_db.py`로 seed에서 DB를 만듭니다 (공통규칙 2.1). 그래서 seed CSV를 바꾸면 J는 작업 기록에 **"모두: DB 다시 만들기"**를 적습니다.
- 서비스는 실행 중에 외부 API나 raw 파일을 읽지 않고 DB만 읽습니다 (공통규칙 1.2).

---

## 2. J가 만드는 데이터

| # | 파일 | 주는 사람 | 언제 | 상태 |
|---|---|---|---|---|
| R1 | **기준 데이터** (기능성 확인 상태 포함). 회신 때는 `oliveyoung_functional_integrated.xlsx`(제품 626개)였으나 **약 1000개로 늘려 만드는 중** | 데이터 담당 | ❓ 확정 전 (6장 #1) | 파일 아직 없음. 받으면 열 이름을 확인해 5장 대응표를 채움 |
| R2 | **성분 사전** (표준 성분, 별칭) | 데이터 담당 (성분 표준화) | **12/15까지 제품 50개분** | 형식 합의 완료 (3-2) |
| R3 | **제품-성분 연결** (제품별 전성분을 표준 성분에 연결) | 데이터 담당 (성분 표준화) | **12/15까지 제품 50개분** | 형식 합의 완료 (3-3) |
| R4 | **알레르기 유발 성분 목록** (25개 이름) | 데이터 담당 | 받음 대기 | 형식 합의 완료 (3-6) |

- `제목 없는 스프레드시트.xlsx`, `mvp_v4(기능성_400개).xlsx`는 **최종본이 아니라 쓰지 않습니다.**
- "후보" 3개 같은 예전 파일의 값은 기준 데이터에서 쓰지 않습니다.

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
| `product_id` | 예 | 정수 | **기준 데이터 번호 그대로.** 빈 번호가 있어도 다시 매기지 않음. `원본_product_id`(101부터)와 다른 번호 |
| `goods_no` | 예 | 문자 | 판매처 상품번호. 다른 파일과 제품을 대조할 때 씀 |
| `product_name` | 예 | 문자 | 제품명 |
| `brand` | 예 | 문자 | 브랜드 |
| `category` | 예 | 문자 | 원본 값 그대로 (`lotion/cream`, `cleanser`, `suncare`, `toner`, `ampoule` 등). 합치거나 바꾸지 않음 |
| `volume` | 아니오 | 문자 | 용량 (예: `240ml`) |
| `image_url` | 아니오 | URL | 제품 사진. 없으면 빈칸 (화면은 기본 이미지) |
| `ingredients_raw` | 아니오 | 문자 | 전성분 원문 한 줄 그대로. 없으면 빈칸 |
| `functional_check_status` | 예 | 코드 | `registered` / `not_registered` / `unconfirmed` (공통규칙 1.5). 1.5에 없는 값(예: `N`)은 `unconfirmed`로 |
| `functional_checked_at` | 아니오 | 날짜 | 식약처 대조 기준일 (현재 `2026-12-08`) |
| `verification_status` | 예 | 코드 | `verified` / `partially_verified` / `unverifiable` / `manual_review` ❓ 기준 데이터의 어느 열에서 정할지 확인 필요 |
| `source_id` | 아니오 | 정수 | `sources.csv`의 출처 번호 |
| `product_version` | 아니오 | 문자 | 확인 시점 등 버전 (예: `2026-12-08`) |

### 3-2. `ingredients.csv` — 성분 사전 (부록 B `Ingredient`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `ingredient_id` | 예 | 정수 | 표준 성분 번호 |
| `standard_name` | 예 | 문자 | 표준 이름 (한글) |
| `english_name` | 아니오 | 문자 | **확인된 것만.** 모르면 빈칸 |
| `aliases` | 아니오 | 문자 (`\|` 구분) | 같은 성분의 다른 표기 |
| `cas_no` | 아니오 | 문자 | **확인된 것만.** 모르면 빈칸 |

### 3-3. `product_ingredients.csv` — 제품-성분 연결 (부록 B `Product_Ingredient`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `product_id` | 예 | 정수 | 3-1의 번호 |
| `goods_no` | 예 | 문자 | 제품 대조용 |
| `ingredient_order` | 예 | 정수 | 전성분 안에서 몇 번째인지 (1부터) |
| `raw_ingredient_name` | 예 | 문자 | 전성분 원문에 적힌 그대로 (예: `글라이콜릭애씨드(7%)`) |
| `ingredient_id` | 아니오 | 정수 | 3-2의 번호. **매핑 실패면 빈칸** |
| `mapping_status` | 예 | 코드 | `mapped` / `unconfirmed`. `ingredient_id`가 빈칸이면 반드시 `unconfirmed` |

### 3-4. `functional_claims.csv` — 트랙 A 기능성 (부록 B `Functional_Cosmetics_Claim`)

`functional_check_status = registered`인 제품만, **기능 하나에 한 줄**.

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `product_id` | 예 | 정수 | |
| `functional_category_id` | 예 | 코드 | `FT01` 미백 ~ `FT05` 피부장벽 기능 회복·가려움 개선 |
| `api_efficacy_text` | 예 | 문자 | 식약처 효능 문구 **원문 그대로** |
| `registration_status` | 예 | 코드 | `reported` / `reviewed` / `reported_and_reviewed` |
| `active_ingredient` | 아니오 | 문자 | 기능성 인정 성분 |
| `is_estimated` | 예 | 참/거짓 | 인정 성분을 전성분과 고시 성분 대조로 **추정**했으면 `true` |
| `source_id` | 아니오 | 정수 | |
| `mapping_status` | 예 | 코드 | 효능 문구 → FT 태그 매핑 상태 (`mapped` / `unconfirmed`) |
| `verification_status` | 예 | 코드 | `not_reviewed` / `in_review` / `verified` / `rejected` |
| `reviewed_at` | 아니오 | 날짜 | |
| `taxonomy_version` | 예 | 문자 | 태그 체계 버전 (`backend/config.py`와 같게) |

### 3-5. `sources.csv` — 출처 (부록 B `Evidence_Source`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `source_id` | 예 | 정수 | |
| `source_name` | 예 | 문자 | 예: `식약처 기능성화장품 보고품목` |
| `source_url` | 아니오 | URL | **없으면 빈칸** (예전 데이터는 행마다 남아 있지 않은 것이 있음) |
| `source_type` | 예 | 코드 | `mfds_api` / `mfds_notice` / `retailer_page` / `brand_page` / ⏸ `literature` / `manual` |
| `publication_date` | 아니오 | 날짜 | |
| `accessed_at` | 아니오 | 날짜 | 없으면 빈칸. 식약처 대조 기준일은 `2026-12-08` |
| `notes` | 아니오 | 문자 | |

### 3-6. `allergens.csv` — 알레르기 유발 성분 (부록 B `Allergen`)

| 열 | 필수 | 형식 | 설명 |
|---|---|---|---|
| `allergen_id` | 예 | 정수 | 1~25 |
| `allergen_name` | 예 | 문자 | 고시에 적힌 이름 그대로 (예: `아밀신남알`, `벤질알코올`, `리날룰`) |
| `source_id` | 예 | 정수 | 식약처 고시 「화장품 사용할 때의 주의사항 및 알레르기 유발성분 표시에 관한 규정」 (`source_type = mfds_notice`) |

- `ingredient_id`와는 연결하지 않습니다 (데이터 담당 회신).

### 3-7. `product_allergens.csv` — 제품별 알레르기 유발 성분 (부록 B `Product_Allergen`)

🔶 **J가 만드는 파일이 아니라 M이 스크립트(`data/scripts/`)로 만듭니다** (1장 예외). `products.csv`의 `ingredients_raw`를 4-1 규칙으로 나눠 `allergens.csv`의 이름과 정확히 일치하는 것만 적습니다.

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
  - `1,2-헥산다이올`처럼 이름 안의 쉼표는 한 성분입니다.
  - 괄호 안의 쉼표(`5,000ppm`)는 쪼개지 않습니다.
- 원문 이름(`raw_ingredient_name`)은 함량 표기까지 그대로 둡니다 (예: `글라이콜릭애씨드(7%)`).

### 4-2. 성분 매핑

- 성분 표준화한 제품-성분 연결(R3)을 그대로 `product_ingredients.csv`에 옮깁니다. 비슷해 보인다고 새로 매핑하지 않습니다.
- 이름이 비슷해도 다른 성분은 합치지 않습니다 (`알부틴` ≠ `알파-알부틴`).
- 매핑 실패는 `ingredient_id` 빈칸 + `unconfirmed`. 추측해서 채우지 않습니다.

### 4-3. 기능성 확인 상태

- 기준 데이터의 상태를 `registered` / `not_registered` / `unconfirmed`로 바꿉니다.
- 1.5에 없는 값은 `unconfirmed`로 바꿉니다. **알려진 사례: `product_id` 62번(`N`) → `unconfirmed`**
- `unconfirmed`를 `not_registered`로 바꾸지 않습니다.
- 건수는 달라질 수 있습니다. 회신 때(626개 기준)는 302 / 290 / 34였고, 사람 검수가 남아 있고 제품도 늘어나는 중입니다. 새로 추가된 제품 중 아직 조회하지 않은 것은 `unconfirmed`로 들어옵니다.

### 4-4. 알레르기 유발 성분 대조 → `product_allergens.csv`

- 4-1 규칙으로 나눈 성분 하나하나를 25개 이름과 비교합니다.
- **이름 전체가 정확히 같을 때만** 찾은 것으로 봅니다. 일부만 같으면 아닙니다 (`신남알` ↛ `헥실신남알`).
- ❓ 함량 표기가 붙은 원문(`리날룰(0.01%)` 등)은 괄호를 떼고 비교할지 데이터 담당과 확인 필요.
- 찾지 못했다고 "들어 있지 않음"으로 기록하지 않습니다. `product_allergens.csv`에 줄이 없을 뿐입니다 (일정 함량 이하는 표기되지 않을 수 있음).

---

## 5. 기준 데이터 열 → seed 열 대응표 ❓

J가 엑셀에서 seed 모양으로 옮길 때 참고하는 표입니다. 기준 데이터(R1)가 확정되면 J가 채웁니다. 이전 파일(`제목 없는 스프레드시트.xlsx`)의 열 이름으로 예상한 대응입니다.

| 기준 데이터 열 (예상) | seed 열 | 변환 |
|---|---|---|
| `product_id` | `products.product_id` | 그대로 |
| `goods_no` | `products.goods_no` | 그대로 |
| `name` | `products.product_name` | 그대로 |
| `brand` | `products.brand` | 그대로 |
| `category` | `products.category` | 그대로 |
| `volume` | `products.volume` | 그대로 |
| `image_url` | `products.image_url` | 그대로 |
| `ingredients_list` 또는 `raw_ingredients` | `products.ingredients_raw` | ❓ 둘 중 어느 쪽이 원문인지 확인 |
| `check_status` | `products.functional_check_status` | 4-3 |
| `효능_원문` | `functional_claims.api_efficacy_text` | 그대로 |
| `기능태그` | `functional_claims.functional_category_id` | ❓ 한글 태그 → `FT01`~`FT05` 대응 확인 |
| 보고·심사 구분 | `functional_claims.registration_status` | 보고 → `reported`, 심사 → `reviewed`, 보고+심사 → `reported_and_reviewed` |
| `인정_성분` | `functional_claims.active_ingredient` | 그대로 |
| (추정 여부) | `functional_claims.is_estimated` | ❓ 열 이름 확인 |
| `data_grade` / `data_issue` | `products.verification_status` | ❓ 대응 규칙 확인 |

---

## 6. 아직 확인할 것 ❓

| # | 항목 | 누구에게 | 막는 것 |
|---|---|---|---|
| 1 | **최종 기준 데이터 파일은 언제, 어떤 이름으로 나오나?** 제품 수(약 1000개?)도 확정. 받으면 5장 대응표 확정 | 데이터 담당 | 변환 스크립트, 실제 DB |
| 1-1 | **제품을 늘릴 때 기존 `product_id`를 그대로 두나?** 새 제품만 뒤에 번호를 붙이는지 (번호를 다시 매기면 성분·기능성 데이터가 다른 제품에 잘못 붙음) | 데이터 담당 | **가장 중요.** 모든 seed 파일 연결 |
| 2 | **제품이 늘어도 성분 표준화는 12/15까지 "50개 먼저"가 그대로인가?** 그렇다면 어떤 50개로 할지 선정 (시연용 화장대·새 제품 조합이 들어가야 함). 급하게 전체를 하면 매핑 실수로 틀린 중복 결과가 나올 수 있음 | 데이터 담당 + 기획 | 시연·사용성 테스트, 결과 정확도 |
| 3 | 제품 검수 상태(`verification_status`)를 어느 열로 정할지 | 데이터 담당 | `products.csv` |
| 4 | 알레르기 대조 때 함량 표기 괄호 처리 | 데이터 담당 | `product_allergens.csv` |
| 5 | 기능성 취소 품목 전수 확인 결과 (기존 확정분·심사 품목) | 데이터 담당 (확인 후 알려주기로 함) | `functional_claims.csv` 정확도 |
| 6-1 | ~~데이터 만드는 방식~~ ✅ 12-11 확정: J가 저장소 밖(엑셀)에서 3장 모양 CSV를 직접 만들어 `data/seed/`에 넣음. 변환 스크립트 없음. 예외: `product_allergens.csv`는 M이 스크립트로 (🔶) | — | — |
| 6 | ~~개발용 DB 관리 방식~~ ✅ 12-10 확정: DB 파일은 Git에 올리지 않고, seed CSV + `schema.sql` + `data/scripts/build_db.py`로 각자 만듦 (공통규칙 2.1) | — | — |
| 7 | 제품 카테고리가 5종(`cleanser`, `toner`, `ampoule`, `lotion/cream`, `suncare`) 말고 더 있는지. 루틴 단계가 이 5종이라, 밖의 값은 루틴에 넣을 수 없음 | 데이터 담당 | 루틴 (공통규칙 2.6) |
| 8 | 전성분의 향료 표기가 `향료` 한 단어인지, `향료(리모넨, …)`처럼 괄호가 붙기도 하는지 | 데이터 담당 | 비교 표의 향료 표기 (공통규칙 2.5.2) |

---

## 7. 변경 이력

| 버전 | 날짜 | 내용 | 작성 |
|---|---|---|---|
| v0.5 | 2026-12-11 | 데이터 만드는 방식 확정: J가 엑셀에서 seed CSV를 직접 만들어 `data/seed/`에 넣음(변환 스크립트 없음), `data/raw/`는 선택, `build_db.py`가 검사. 4장을 "엑셀에서 만들 때 지킬 규칙"으로, `product_allergens.csv`는 M이 스크립트로(🔶) | M |
| v0.4 | 2026-12-10 | 6장 #6 개발용 DB 관리 방식 확정 (seed CSV로 각자 DB 만들기) | M |
| v0.3 | 2026-12-10 | 화면 인벤토리 v1.0 반영: 6장에 카테고리 5종·향료 표기 확인 추가, 사용자 루틴은 seed가 아님을 명시 | M |
| v0.2 | 2026-12-10 | 기준 데이터 제품 수를 "확정 전(약 1000개로 진행 중)"으로 수정, 6장에 최종 파일·`product_id` 유지·50개 우선 확인 항목 추가 | M |
| v0.1 | 2026-12-10 | 초안 작성 (데이터 담당 회신 기준) | M |
