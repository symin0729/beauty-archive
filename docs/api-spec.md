# 뷰티 아카이브 API 명세서

> 문서 버전: v0.7 (화면 인벤토리 v1.0 반영. 🔶 표시가 확정되면 v1.0) · 작성: 2026-12-10 · 작성: M
> 함께 볼 문서: [`docs/공통규칙.md`](공통규칙.md) (코드값 1.5, 응답 규칙 3.4, 부록 A~D) · [`docs/planning/screen-inventory.md`](planning/screen-inventory.md) (화면 구성·흐름 원본) · [`docs/planning/mvp-scope.md`](planning/mvp-scope.md) (Must/Should)
>
> **표시**
> - 🔶 **제안**: 이 초안에서 처음 정한 것. 팀 확인 후 확정합니다.
> - ❓ **미정**: 공통규칙 7장의 미결 사항이라 비워 둔 것. 정해지기 전에는 구현하지 않습니다.
> - ⏸ **보류**: 트랙 B. 구현하지 않습니다.
> - `Must` / `Should`: `mvp-scope.md`의 범위 구분

이 문서가 정해지면 프론트 담당과 백엔드 담당은 각자 AI에게 "`docs/api-spec.md`대로 만들어줘"라고 시킬 수 있습니다. 코드가 생긴 뒤에는 FastAPI가 자동으로 만드는 `/docs` 화면이 이 문서와 같은지 확인합니다. 둘이 다르면 이 문서를 먼저 고치고 팀에 알립니다.

---

## 1. 전체 구조

이 서비스는 **서버가 화면(HTML)을 만들어 보내는 방식**입니다 (공통규칙 4.1). 그래서 주소가 두 종류입니다.

| 종류 | 주소 모양 | 돌려주는 것 | 만드는 파일 | 누가 쓰나 |
|---|---|---|---|---|
| **화면 주소** | `/vanity`, `/compare?base_product_id=101` | 완성된 HTML 화면 | `backend/features/<기능>/pages.py` + `frontend/` 템플릿 | 사용자 브라우저 |
| **JSON API** | `/api/vanity`, `/api/compare` | JSON 데이터 | `backend/features/<기능>/routes.py` | `/docs` 확인, 테스트, 꼭 필요한 작은 JS |

```text
브라우저 ──(화면 주소)──> pages.py ──┐
                                      ├──> service.py ──> repository.py ──> DB
/docs·테스트 ──(JSON API)──> routes.py ──┘
```

- **두 주소는 같은 `service.py` 함수를 부릅니다.** 그래서 JSON API의 응답 모양(4~7장)이 곧 **템플릿이 받는 데이터 모양**입니다. 예를 들어 통합 분석 화면 템플릿은 4-8의 `IntegratedResult`를 그대로 받아 그립니다.
- **버튼 동작은 HTML `<form>`으로 처리합니다.** 화장대 추가·삭제, 루틴 넣기·빼기, 프로필 저장, `분석하기`가 해당돼요. JavaScript 없이 동작하고, 처리 후 다음 화면으로 이동시킵니다(5장). 입문자가 가장 실수하기 어려운 방식입니다.

### 1-1. "누구의" 화장대·프로필인가

**결정 (2026-12-10): 비회원으로 모든 기능을 쓸 수 있고, 원하면 소셜 로그인도 할 수 있습니다.**

| 사용자 | 어떻게 알아보나 | 쓸 수 있는 기능 |
|---|---|---|
| 비회원 | 시작 화면에서 **정책에 동의하고 "로그인 없이 시작"을 누르면** 서버가 비회원 사용자를 만들고, **추측할 수 없는 임의 문자열(토큰)**을 브라우저 쿠키에 저장 | 전부 (프로필, 화장대, 루틴, 분석, 비교) |
| 소셜 로그인 회원 | 소셜 로그인 후 서버가 로그인 상태를 쿠키(세션)에 저장 | 전부 + 다른 기기에서도 같은 화장대 |

- **API 주소에는 사용자 번호를 넣지 않습니다.** `/api/users/3/vanity`가 아니라 `/api/vanity`처럼 씁니다. 회원이든 비회원이든 주소와 응답 모양은 같습니다.
- "지금 요청한 사람"은 `backend/common/`의 함수 하나(`get_current_user_id()`)가 알아냅니다. 순서:
  1. 로그인 상태면 → 그 회원의 `user_id`
  2. 아니고 비회원 쿠키가 있으면 → 그 비회원의 `user_id`
  3. 둘 다 없으면 → `None`. 화면 주소는 시작 화면(`/`)으로 보내고, JSON API는 `401 NO_USER`
- 비회원 사용자는 시작 화면의 `POST /start`(정책 동의)에서만 만듭니다. 🔶 이때 `User.terms_version`(동의한 정책 버전)과 `terms_agreed_at`(동의 시각)을 저장합니다.
- 쿠키에는 `user_id` 숫자를 그대로 넣지 않습니다. 숫자만 바꾸면 남의 화장대를 볼 수 있기 때문입니다. `HttpOnly`로 설정합니다.
- **로그인 구현 전 개발용 임시 규칙:** 이 함수가 항상 `1`(개발용 사용자)을 돌려줘도 됩니다. 함수 하나만 바꾸면 되도록 다른 코드는 이 함수만 씁니다.

**사용자 테이블** (공통규칙 부록 B `User`)

| 필드 | 설명 |
|---|---|
| `user_id` | 번호 |
| `user_type` | `guest`(비회원) / `member`(회원) |
| `guest_token` | 비회원 쿠키 토큰 (회원은 `null`) |
| `social_provider` | `kakao`, `google` 등 (비회원은 `null`) |
| `social_user_id` | 소셜 서비스가 준 사용자 ID |
| `terms_version` | 🔶 동의한 정책 버전 (예: `2026-12-10`) |
| `terms_agreed_at` | 🔶 정책에 동의한 시각 |
| `created_at` | 만든 시각 |

- 개인정보는 최소한만 받습니다. 소셜 서비스의 사용자 ID만 저장하고, 이름·이메일·전화번호는 저장하지 않습니다. 프로필의 닉네임은 사용자가 원할 때만 입력합니다.
- ❓ 정책 동의 문구(수집 항목, 보관 기간 등)는 아직 정하지 않았습니다 (공통규칙 7장).

**로그인 주소** (화면 주소, JSON API 아님)

| 주소 | 하는 일 |
|---|---|
| `GET /auth/login/{provider}` | 소셜 로그인 화면으로 보냄 |
| `GET /auth/callback/{provider}` | 소셜 로그인 후 돌아오는 주소. 회원을 찾거나 만들고 `/vanity`로 이동 |
| `POST /auth/logout` | 로그아웃 후 `/`로 이동 |

**12/15 범위: 소셜 로그인은 Should** (12-10 확정, 비회원 기능은 Must)

**12-10 확정**
- 로그인 코드는 `backend/features/auth/`에 둡니다 (화면 템플릿이 필요하면 `frontend/features/auth/`).
- 비회원으로 쓰던 화장대·루틴·프로필은 로그인할 때 회원 계정으로 **옮깁니다**. 옮긴 뒤 비회원 쿠키는 지웁니다 🔶.

**❓ 아직 정할 것**
- 소셜 로그인 제공자: 미정. 조건은 **무료로 쓸 수 있는 곳**입니다 (카카오·구글·네이버 모두 기본 로그인은 무료로 알려져 있으나 ❓ 확인 필요). 제공자마다 개발자 앱 등록과 키가 필요하고, 키는 `.env`에만 넣습니다.
- 로그인한 회원 계정에 이미 화장대·프로필이 있을 때 비회원 데이터를 어떻게 할지 (예: 합치기 / 회원 데이터 유지)

---

## 2. 공통 규칙

### 2-1. 주소·형식

| 항목 | 규칙 |
|---|---|
| JSON API 주소 | 모두 `/api/`로 시작. 소문자와 하이픈만 사용 |
| 필드 이름 | 영어 소문자 + 밑줄 (`product_name`). 공통규칙 부록 B와 같은 이름 |
| 코드값 | 공통규칙 1.5 표의 값만 사용 |
| 날짜·시각 | ISO 8601, 한국 시간 (`2026-12-10T14:30:00+09:00`) |
| 번호(ID) | 정수 (`product_id: 101`). 단, 태그 ID는 `"FT01"` 같은 문자열 |
| 값이 없음 | 필드는 빼지 않고 `null`로 보냄. 목록은 빈 배열 `[]` |
| 성공 응답 | 데이터를 그대로 보냄 (아래 각 API의 응답 예시). 감싸는 상자(`{"data": ...}`)는 쓰지 않음 |

### 2-2. 오류 응답 형식

오류일 때는 항상 이 모양으로 보냅니다. `backend/common/errors.py`에서 한 번만 정의합니다.

```json
{
  "error": {
    "code": "PRODUCT_NOT_FOUND",
    "message": "등록되지 않은 제품입니다."
  }
}
```

| `code` | HTTP 상태 | 언제 | 화면 안내 예시 |
|---|---|---|---|
| `PRODUCT_NOT_FOUND` | 404 | 없는 `product_id`를 요청함 | 등록되지 않은 제품입니다. |
| `ALREADY_IN_VANITY` | 409 | 이미 화장대에 있는 제품을 또 추가함 (AC-03) | 이미 내 화장대에 있는 제품이에요. |
| `NOT_IN_VANITY` | 404 | 화장대에 없는 제품을 삭제하거나 루틴에 넣으려 함 | 내 화장대에 없는 제품이에요. 먼저 화장대에 추가해 주세요. |
| `NOT_IN_ROUTINE` | 404 | 그 루틴에 없는 제품을 빼려 함 | 이 루틴에 없는 제품이에요. |
| `ROUTINE_STEP_OCCUPIED` | 409 | 루틴의 그 단계(카테고리)에 이미 다른 제품이 있음 (한 단계 1개) | 이 단계에는 이미 다른 제품이 있어요. 먼저 빼 주세요. |
| `CATEGORY_NOT_IN_ROUTINE` | 422 | 루틴 5단계에 없는 카테고리 제품을 루틴에 넣으려 함 | 이 제품은 루틴 단계에 넣을 수 없어요. 그 외 보유 제품으로 보관돼요. |
| `NO_USER` | 401 | 사용자 쿠키가 없음 (시작 화면에서 동의하기 전) | 처음 화면에서 시작해 주세요. |
| `INVALID_REQUEST` | 422 | 요청 값 형식이 틀림 (FastAPI 자동 검사 결과도 이 모양으로 바꿔서 보냄) | 입력한 값을 다시 확인해 주세요. |
| `ANALYSIS_NOT_FOUND` | 404 | 없는 분석 결과, 또는 **다른 사람의** 분석 결과를 요청함 (둘을 구분하지 않음) | 분석 결과를 찾을 수 없어요. |
| `ANALYSIS_FAILED` | 500 | 분석 중 예상하지 못한 문제가 생김 | 분석 중 문제가 생겼어요. 잠시 후 다시 시도해 주세요. |

### 2-3. 공통규칙의 "오류 4종"은 이렇게 나뉩니다

| 공통규칙 3.4의 구분 | 이 API에서 | 이유 |
|---|---|---|
| 제품 미등록 | 오류 `PRODUCT_NOT_FOUND` | 요청 자체가 성립하지 않음 |
| **데이터 누락** | **오류가 아님.** 정상 응답(200)에 `result_status: "pending"` 또는 `"partial"`과 `missing` 목록을 담아 보냄 | 공통규칙 3.4 "데이터 부족은 정상 응답" |
| 분석 실패 | 오류 `ANALYSIS_FAILED` | 서버 문제 |
| 네트워크 오류 | 서버가 보내는 오류가 아님. 화면을 못 불러올 때 브라우저 쪽에서 안내 | 서버에 요청이 닿지 않은 경우 |

---

## 3. 공통 데이터 모양

여러 API가 같이 쓰는 모양입니다. `schemas.py`에 같은 이름의 Pydantic 클래스로 만듭니다.

### 3-1. `ProductSummary` (제품 카드용)

검색 결과, 화장대·루틴 목록, 분석·비교 결과의 제품 표시에 씁니다. `frontend/common/_macros.html`의 `product_card(p)`가 이 모양을 받습니다.

```json
{
  "product_id": 101,
  "product_name": "글리코릭 애시드 7% 엑스폴리에이팅 토너",
  "brand": "디오디너리",
  "category": "toner",
  "volume": "240ml",
  "image_url": "https://image.oliveyoung.co.kr/...",
  "verification_status": "verified"
}
```

- `category`는 데이터의 원본 값을 그대로 씁니다: `cleanser`, `toner`, `ampoule`, `lotion/cream`, `suncare` (5종 확정, 공통규칙 2.6). 이 값이 그대로 루틴 단계입니다.
- `image_url`은 제품 카드 사진 주소입니다. 값이 없거나 깨지면 기본 이미지를 보여줍니다 (공통규칙 4.2.1).

### 3-2. `MissingItem` (빠진 데이터 표시용)

```json
{
  "product_id": 205,
  "reason": "ingredients_missing",
  "detail": "전성분 정보가 없어 비교하지 못했어요."
}
```

`reason` 값 (공통규칙 1.5 `missing_reason`)

| `reason` | 뜻 | 결과에 주는 영향 |
|---|---|---|
| `ingredients_missing` | 전성분 원문이 없음 | 그 제품은 비교에서 빠짐 |
| `mapping_unconfirmed` | 일부 성분이 표준 성분으로 매핑되지 않음 (`detail`에 성분명) | 매핑된 성분만 비교 → `partial` |
| `product_unverified` | 제품 검수 상태가 `unverifiable` 또는 `manual_review` | 그 제품은 비교에서 빠짐 |
| `functional_unverified` | 기능성 확인 상태가 `unconfirmed` | 기능 중복에서만 빠짐 |
| `not_enough_products` | 비교 가능한 제품이 2개 미만 | 전체 `pending` |
| `routine_empty` | 고른 루틴에 제품이 없음 | 전체 `pending` |

### 3-3. `ProductFacts` (제품 한 개의 사실 정보)

제품 정보(4-2), 제품 간 비교 표(4-11)의 칸 하나, 통합 분석 #3의 칸 하나가 모두 이 모양입니다. **판정은 들어 있지 않고 데이터에 있는 사실만** 담습니다.

```json
{
  "product": { "...ProductSummary...": "" },
  "product_version": "2026-12-08",
  "ingredients_raw": "정제수, 글라이콜릭애씨드(7%), 다마스크장미꽃수, 향료, ...",
  "ingredients": [
    { "ingredient_order": 1, "raw_ingredient_name": "정제수", "ingredient_id": 1, "standard_name": "정제수", "mapping_status": "mapped" },
    { "ingredient_order": 2, "raw_ingredient_name": "글라이콜릭애씨드(7%)", "ingredient_id": 57, "standard_name": "글라이콜릭애씨드", "mapping_status": "mapped" },
    { "ingredient_order": 3, "raw_ingredient_name": "○○추출물", "ingredient_id": null, "standard_name": null, "mapping_status": "unconfirmed" }
  ],
  "functional_check_status": "registered",
  "functional_checked_at": "2026-12-08",
  "functional_tags": [
    { "function_id": "FT01", "function_name": "미백", "ingredient_names": ["나이아신아마이드"], "is_estimated": false, "source_id": 12 },
    { "function_id": "FT02", "function_name": "주름 개선", "ingredient_names": ["아데노신"], "is_estimated": true, "source_id": 12 }
  ],
  "allergens": [
    { "allergen_id": 3, "allergen_name": "리날룰", "raw_ingredient_name": "리날룰" }
  ],
  "fragrance_status": "listed",
  "general_tags": null,
  "source": { "source_url": "https://www.oliveyoung.co.kr/...", "accessed_at": "2026-12-08" }
}
```

| 필드 | 설명 |
|---|---|
| `ingredients_raw` | 전성분 원문 한 줄 그대로 (부록 B `Product.ingredients_raw`). 없으면 `null` |
| `ingredients` | 원문을 쪼갠 성분 목록. **`ingredient_order` 순서 그대로**(원문 순서) 보냄. 매핑 안 된 성분도 빼지 않고 `unconfirmed`로 보냄 |
| `functional_check_status` | 기능성 확인 상태 (공통규칙 1.5): `registered` / `not_registered` / `unconfirmed` |
| `functional_checked_at` | 식약처 대조 기준일. `not_registered` 문구에 함께 보여줌 |
| `functional_tags` | 트랙 A 기능성 태그 (FT01~FT05). `registered`일 때만 채워짐, 아니면 `[]`. 전성분만 보고 채우지 않음 (AC-17) |
| `functional_tags[].ingredient_names` | 그 태그의 기능성 인정 성분 (`Functional_Cosmetics_Claim.active_ingredient`). **가나다순**으로 정렬해서 보냄 |
| `functional_tags[].is_estimated` | `true`면 인정 성분을 전성분과 고시 성분 대조로 추정한 값. 화면에 "추정" 표시 |
| `allergens` | 전성분에서 **이름이 정확히 일치해** 찾은 식약처 고시 알레르기 유발 성분 (`Product_Allergen`). 못 찾으면 `[]` |
| `fragrance_status` | 향료 표기 (공통규칙 1.5, 2.5.2): `listed` / `not_listed` / `unknown` |
| `general_tags` | ⏸ 트랙 B(원료적 효능) 자리. 지금은 항상 `null`이고 화면에 **"준비 중"** 표시 |

- 회피 성분은 등록 방식이 정해지지 않아 필드를 두지 않습니다 (공통규칙 7장). 화면에는 자리만 둡니다.
- 전성분이 없는 제품은 `ingredients_raw: null`, `ingredients: []`, `allergens: []`, `fragrance_status: "unknown"`입니다 (오류 아님).

**화면 문구 (공통규칙 1.4, 1.5, 2.5.1, 2.5.2)**

| 경우 | 문구 |
|---|---|
| `functional_check_status = registered` | 기능성 태그와 성분명 표시 (예: "미백 · 나이아신아마이드") |
| `functional_check_status = not_registered` | "기능성 보고·심사 내역 없음 (2026-12-08 기준)" (`functional_checked_at` 사용) |
| `functional_check_status = unconfirmed` | "기능성 여부를 아직 확인하지 못했어요." **"기능성 아님"으로 쓰지 않음** |
| `is_estimated = true` | 성분명 옆에 "(추정)" |
| `allergens`가 있음 | "식약처 고시 알레르기 유발 성분 표시: 리날룰, 벤질알코올" |
| `allergens`가 `[]` | "전성분 표기에서 고시 알레르기 유발 성분을 찾지 못했어요. 일정 함량 이하는 표기되지 않을 수 있어요." **"없음", "안전"으로 쓰지 않음** |
| `fragrance_status = listed` | "향료 표기 있음" |
| `fragrance_status = not_listed` | "향료 표기 없음" **"향료 프리", "무향"으로 쓰지 않음** |
| `fragrance_status = unknown` | "전성분 정보가 없어 확인할 수 없어요." |
| `general_tags = null` | "원료적 효능 정보는 준비 중이에요." |

### 3-4. `OverlapReport` (루틴 중복 분석 한 덩어리)

통합 분석 #1(지금 루틴)과 #2(바꾼 루틴)가 같은 모양을 씁니다.

```json
{
  "products": [
    { "product": { "...ProductSummary...": "" }, "product_version": "2026-12-08", "included": true },
    { "product": { "...ProductSummary...": "" }, "product_version": "2026-12-08", "included": true },
    { "product": { "...ProductSummary...": "" }, "product_version": null, "included": false }
  ],
  "result_status": "partial",
  "common_ingredients": {
    "status": "overlap_found",
    "items": [
      { "ingredient_id": 3, "standard_name": "글리세린", "product_ids": [101, 102] },
      { "ingredient_id": 41, "standard_name": "나이아신아마이드", "product_ids": [101, 102] }
    ]
  },
  "functional_overlap": { "status": "pending", "items": [] },
  "general_overlap": null,
  "missing": [
    { "product_id": 205, "reason": "ingredients_missing", "detail": "전성분 정보가 없어 비교하지 못했어요." }
  ]
}
```

| 필드 | 설명 |
|---|---|
| `products` | 분석한 루틴 제품 (루틴 단계 순서: 클렌저 → 토너 → 앰플 → 로션/크림 → 선케어). `included: false`면 `missing`에 이유가 있음 |
| `result_status` | 전체 결과 상태 (아래 판정 규칙) |
| `common_ingredients` | **공통 성분.** 같은 `ingredient_id`를 가진 제품 목록 (AC-04, AC-14). 2개 이상 제품에 있는 성분만 |
| `functional_overlap` | **트랙 A 기능성 중복** (FT01~FT05). Should(S1) 전에는 `status: "pending"`, `items: []` |
| `general_overlap` | ⏸ **트랙 B.** 보류라 항상 `null` (AC-15) |
| `missing` | 빠진 데이터 목록 (`MissingItem`). 비어 있지 않으면 화면에 반드시 보여줌 (AC-09) |

`functional_overlap.items` 한 개의 모양 (Should, S1에서 확정)

```json
{ "function_id": "FT01", "function_name": "미백", "product_ids": [101, 102], "source_ids": [12, 13] }
```

#### `result_status` 판정 규칙

| 순서 | 조건 | `result_status` |
|---|---|---|
| 1 | 비교에 들어간(`included: true`) 제품이 2개 미만 | `pending` (`missing`에 `not_enough_products` 또는 `routine_empty`) |
| 2 | `missing`이 하나라도 있음 (일부 제품 제외, 일부 성분 미매핑 등) | `partial` |
| 3 | 모든 데이터가 갖춰졌고 공통 성분 또는 기능 중복이 있음 | `overlap_found` |
| 4 | 모든 데이터가 갖춰졌고 겹치는 것이 없음 | `no_overlap` |

- `common_ingredients.status`, `functional_overlap.status`도 같은 4가지 값을 각자 가집니다. 화면은 영역마다 이 값으로 배지를 보여줍니다.
- **Should(S1) 전에는 전체 `result_status`를 공통 성분 기준으로만 판정합니다.** 기능 중복 계산이 아직 범위 밖이라 `functional_unverified`를 `missing`에 넣지 않습니다. S1을 시작할 때 이 줄을 지우고 기능성까지 포함해 판정합니다.
- 성분 표준화가 덜 된 동안에는 `mapping_unconfirmed` 때문에 `partial`이 자주 나올 수 있습니다. 데이터가 부족한 걸 솔직하게 보여주는 것이므로 정상입니다.
- `partial`이어도 찾은 중복은 `items`에 모두 보여줍니다. 그리고 확인하지 못한 범위(`missing`)를 따로 보여줍니다.

---

## 4. JSON API 목록

| # | 메서드·주소 | 하는 일 | 폴더 | 범위 |
|---|---|---|---|---|
| 4-1 | `GET /api/products` | 제품 검색 | `products` | Must (M1) |
| 4-2 | `GET /api/products/{product_id}` | 제품 한 개의 사실 정보 (`ProductFacts`) | `products` | Must (M8의 재료) |
| 4-3 | `GET /api/vanity` | 내 화장대 (루틴 3개 + 그 외 보유 제품) | `vanity` | Must (M2, M3) |
| 4-4 | `POST /api/vanity` | 화장대에 추가 | `vanity` | Must (M2) |
| 4-5 | `DELETE /api/vanity/{product_id}` | 화장대에서 삭제 (루틴에서도 빠짐) | `vanity` | Must (M2) |
| 4-6 | `POST /api/routines/{routine_type}/items` | 루틴에 제품 넣기 | `vanity` | Must (M3) |
| 4-7 | `DELETE /api/routines/{routine_type}/items/{product_id}` | 루틴에서 제품 빼기 | `vanity` | Must (M3) |
| 4-8 | `POST /api/analysis/routine` | 통합 분석 #1: 고른 루틴 분석 | `analysis` | Must (M4, M5) |
| 4-9 | `POST /api/analysis/replace` | 통합 분석 #1·#2·#3: 한 단계를 새 제품으로 바꿔 분석 | `analysis` | Should (S2) |
| 4-10 | `GET /api/analysis/{analysis_id}` | 저장된 통합 분석 결과 다시 보기 | `analysis` | Must (M4) |
| 4-11 | `GET /api/compare` | 제품 간 비교 표 (기준 포함 최대 3개) | `analysis` | Must (M8) |
| 4-12 | `GET /api/profile` | 프로필 조회 | `profile` | Must (M6) |
| 4-13 | `PUT /api/profile` | 프로필 저장·수정 | `profile` | Must (M6) |
| 4-14 | `DELETE /api/profile` | 프로필 초기화 | `profile` | Must (M6) |
| 4-15 | `GET /api/profile/options` | 프로필 선택지 목록 | `profile` | Must (M6) |
| 4-16 | `GET /api/products/{product_id}/functional` | 기능성(트랙 A) 원문 정보 | `functional` | Should (S1) |
| 4-17 | `GET /api/evidence/{source_id}` | 근거·출처 상세 | `evidence` | Should (S3) |

### 4-1. 제품 검색 `GET /api/products`

화면: S-01-1 (화장대에 추가), S-02-1 (바꿔 넣을 새 제품), S-03 (비교할 제품 담기)

| 요청 값 (주소 뒤 `?`) | 필수 | 설명 |
|---|---|---|
| `q` | 아니오 | 검색어. 제품명·브랜드명에 포함되면 찾음 |
| `brand` | 아니오 | 브랜드로 거르기 |
| `category` | 아니오 | 카테고리로 거르기 (원본 값). S-02-1에서는 바꿀 단계의 카테고리로 고정 |
| `page` | 아니오 | 페이지 번호, 기본 `1` |
| `size` | 아니오 | 한 페이지 개수, 기본 `20`, 최대 `50` |

응답 `200`

```json
{
  "items": [ { "product_id": 101, "product_name": "...", "brand": "...", "category": "toner", "volume": "240ml", "image_url": "...", "verification_status": "verified" } ],
  "total": 1,
  "page": 1,
  "size": 20
}
```

- 결과가 없으면 `items: []`, `total: 0`. 오류가 아닙니다. 화면에는 **"찾는 제품이 아직 등록되지 않았어요."** 문구만 보여줍니다 (12-10 확정).
- 등록 요청이나 사용자가 직접 입력하는 기능은 만들지 않습니다.

### 4-2. 제품 정보 `GET /api/products/{product_id}`

이 API만 쓰는 화면은 없습니다 (PRD v5.4의 "새 제품 상세" 화면은 없어짐). 제품 간 비교 표(4-11)와 통합 분석 #3이 **같은 service 함수**로 제품 한 개의 정보를 만들고, 이 API는 `/docs` 확인·테스트용입니다. **분석을 실행하지 않습니다.**

응답 `200`: `ProductFacts` (3-3)에 `in_vanity`(지금 사용자의 화장대에 있는지)를 더한 모양

- 오류: 없는 제품 → `404 PRODUCT_NOT_FOUND`

### 4-3. 내 화장대 `GET /api/vanity`

화면: S-01 내 화장대 (= 메인 화면)

응답 `200`

```json
{
  "routines": [
    {
      "routine_type": "main",
      "steps": [
        { "category": "cleanser", "product": { "...ProductSummary...": "" } },
        { "category": "toner", "product": { "...ProductSummary...": "" } },
        { "category": "ampoule", "product": null },
        { "category": "lotion/cream", "product": { "...ProductSummary...": "" } },
        { "category": "suncare", "product": null }
      ],
      "count": 3
    },
    { "routine_type": "sub1", "steps": [ "...같은 모양..." ], "count": 1 },
    { "routine_type": "sub2", "steps": [ "...같은 모양..." ], "count": 0 }
  ],
  "other_products": [
    {
      "category": "toner",
      "items": [ { "product": { "...ProductSummary...": "" }, "added_at": "2026-12-10T14:30:00+09:00" } ]
    }
  ],
  "vanity_count": 6
}
```

| 필드 | 설명 |
|---|---|
| `routines` | 항상 3개 (`main`, `sub1`, `sub2` 순서). 각 루틴의 `steps`는 항상 5개, 루틴 단계 순서. 빈 단계는 `product: null` |
| `other_products` | **어느 루틴에도 넣지 않은** 화장대 제품. 카테고리별로 묶음 (루틴 단계 순서, 그 밖의 카테고리는 맨 뒤). 묶음 안은 최근 추가 순. 제품이 없는 카테고리는 빼고 보냄 |
| `vanity_count` | 화장대 제품 전체 수 (같은 제품이 여러 루틴에 있어도 1개로 셈) |

- 화장대가 비어 있으면 `routines`의 모든 단계가 `null`, `other_products: []`, `vanity_count: 0`. 화면은 첫 제품 등록을 안내합니다 (공통규칙 4.3).

### 4-4. 화장대에 추가 `POST /api/vanity`

요청

```json
{ "product_id": 101 }
```

응답 `201`: `{ "product": { ...ProductSummary... }, "added_at": "..." }`

- 추가한 제품은 먼저 **그 외 보유 제품**에 들어갑니다. 루틴에는 4-6으로 넣습니다.
- 오류: 없는 제품 → `404 PRODUCT_NOT_FOUND`, 이미 있음 → `409 ALREADY_IN_VANITY` (AC-03)

### 4-5. 화장대에서 삭제 `DELETE /api/vanity/{product_id}`

응답 `204` (내용 없음)

- 그 제품이 들어 있던 **모든 루틴에서도 함께 빠집니다.**
- 오류: 화장대에 없음 → `404 NOT_IN_VANITY`

### 4-6. 루틴에 제품 넣기 `POST /api/routines/{routine_type}/items`

주소의 `routine_type`: `main` / `sub1` / `sub2` (공통규칙 1.5). 다른 값이면 `422 INVALID_REQUEST`

요청

```json
{ "product_id": 101 }
```

응답 `201`: 그 루틴 한 개 (4-3의 `routines` 한 개와 같은 모양)

- **단계는 제품의 `category`로 자동으로 정합니다.** 사용자가 단계를 고르지 않습니다 (AC-19).
- 같은 제품을 다른 루틴에도 넣을 수 있습니다.
- 오류
  - 화장대에 없는 제품 → `404 NOT_IN_VANITY` (화장대에 먼저 추가)
  - 카테고리가 루틴 5단계에 없음 → `422 CATEGORY_NOT_IN_ROUTINE`
  - 그 단계에 이미 다른 제품이 있음 → `409 ROUTINE_STEP_OCCUPIED` 🔶 (자동으로 바꿔 넣지 않고, 먼저 빼게 함)
  - 같은 제품이 이미 그 루틴에 있음 → 오류 없이 그대로 `201`

### 4-7. 루틴에서 제품 빼기 `DELETE /api/routines/{routine_type}/items/{product_id}`

응답 `204`

- 루틴에서만 빠지고 **화장대에는 남습니다.** 다른 루틴에도 없으면 그 외 보유 제품에 보입니다.
- 오류: 그 루틴에 없음 → `404 NOT_IN_ROUTINE`

### 4-8. 통합 분석 #1: 고른 루틴 분석 `POST /api/analysis/routine`

화면: S-01에서 루틴을 고르고 `분석하기` → S-02

요청

```json
{ "routine_type": "main" }
```

응답 `200`: **`IntegratedResult`** (아래). `analysis_type: "routine"`, `replacement`·`replaced_report`·`pair_comparison`은 `null`

#### `IntegratedResult` (4-8, 4-9, 4-10 공통)

```json
{
  "analysis_id": 31,
  "created_at": "2026-12-10T14:35:00+09:00",
  "analysis_type": "replace",
  "routine_type": "main",
  "replacement": {
    "category": "toner",
    "before_product": { "...ProductSummary (A)...": "" },
    "after_product": { "...ProductSummary (B)...": "" }
  },
  "routine_report": { "...OverlapReport: 지금 루틴 (#1)...": "" },
  "replaced_report": { "...OverlapReport: A 대신 B를 넣은 루틴 (#2)...": "" },
  "pair_comparison": {
    "base_product_id": 101,
    "columns": [ { "...ProductFacts (A)...": "" }, { "...ProductFacts (B)...": "" } ]
  },
  "data_version": "2026-12-10.1",
  "rule_version": "0.1.0"
}
```

| 필드 | 설명 |
|---|---|
| `analysis_type` | `routine`(#1만) 또는 `replace`(#1·#2·#3). `Analysis_Run`에도 저장 |
| `routine_type` | 분석한 루틴. 화면 제목에 "메인 루틴 분석"처럼 보여줌 |
| `replacement` | `replace`일 때 바꾼 단계와 제품 A(원래 루틴 제품)·B(새 제품). `routine`이면 `null` |
| `routine_report` | **#1** 지금 루틴의 중복 분석 (`OverlapReport`, 3-4) |
| `replaced_report` | **#2** A 대신 B를 넣은 루틴의 중복 분석. `routine`이면 `null` |
| `pair_comparison` | **#3** A와 B **두 제품만** 나란히 놓은 비교 (4-11의 비교 표와 같은 모양, A가 기준). 루틴의 다른 제품은 들어가지 않음. `routine`이면 `null` |
| `data_version`, `rule_version` | `backend/config.py`의 값 (AC-10) |

- 분석할 때마다 `Analysis_Run`에 한 줄 저장하고, **결과 전체를 `result_json`에 함께 저장**합니다 (공통규칙 3.4). `Analysis_Run.result_status`에는 `routine`이면 #1의, `replace`면 #2의 `result_status`를 넣습니다. 다시 볼 때는 다시 계산하지 않고 저장된 것을 그대로 돌려줍니다 (4-10).
- 루틴이 비어 있으면 오류가 아니라 `routine_report.result_status: "pending"` + `routine_empty`입니다. 다만 화면에서는 빈 루틴의 `분석하기`를 막습니다 (6장).

### 4-9. 통합 분석 #1·#2·#3: 바꿔서 분석 `POST /api/analysis/replace` — Should (S2)

화면: S-02-1에서 루틴 → 단계 → 새 제품을 고르고 `이 제품으로 바꿔 분석하기` → S-02

요청

```json
{ "routine_type": "main", "category": "toner", "new_product_id": 330 }
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `routine_type` | 예 | 바꿔 볼 루틴 |
| `category` | 예 | 바꿀 단계 (루틴 단계 값). 그 단계에 있던 제품이 A |
| `new_product_id` | 예 | 새 제품 B. **화장대에 없어도 됨.** 카테고리가 `category`와 같아야 함 |

응답 `200`: `IntegratedResult` (`analysis_type: "replace"`, 모든 칸 채움)

- **실제 루틴은 바꾸지 않습니다.** 바꿨을 때를 계산해서 보여주기만 합니다.
- 오류
  - 없는 제품 → `404 PRODUCT_NOT_FOUND`
  - 그 단계에 바꿀 제품(A)이 없음, B의 카테고리가 `category`와 다름, B가 A와 같은 제품 → `422 INVALID_REQUEST`

### 4-10. 저장된 통합 분석 결과 `GET /api/analysis/{analysis_id}`

화면: 결과 주소(`/analysis/{analysis_id}`)에서 씀. 4-8·4-9로 분석한 결과를 **다시 계산하지 않고** 저장된 그대로 돌려줍니다.

응답 `200`: `IntegratedResult` (저장할 때의 `data_version`, `rule_version` 그대로)

- 지금 요청한 사람(`get_current_user_id()`)과 분석한 사람(`Analysis_Run.user_id`)이 다르면 `404 ANALYSIS_NOT_FOUND`. 남의 결과가 "있다"는 것도 알려주지 않기 위해 403이 아니라 404로 보냅니다.
- 비회원 쿠키를 지우면 예전 결과를 다시 볼 수 없습니다 (사용자가 바뀐 것으로 봄).

### 4-11. 제품 간 비교 표 `GET /api/compare`

화면: S-03에서 `비교하기` → S-03-1

| 요청 값 (주소 뒤 `?`) | 필수 | 설명 |
|---|---|---|
| `base_product_id` | 예 | 사용자가 지정한 기준 제품 A |
| `product_ids` | 예 | 비교할 제품. 같은 이름으로 여러 번 (`product_ids=205&product_ids=330`). **기준 포함 최대 3개**이므로 1~2개 |

응답 `200`

```json
{
  "base_product_id": 101,
  "columns": [
    { "...ProductFacts (기준 A)...": "" },
    { "...ProductFacts (B)...": "" },
    { "...ProductFacts (C)...": "" }
  ],
  "data_version": "2026-12-10.1",
  "rule_version": "0.1.0"
}
```

- `columns`는 **기준 제품이 맨 앞**, 그다음은 요청한 순서입니다.
- 비교 표는 저장하지 않습니다. 같은 주소를 다시 열면 그때의 데이터로 다시 만듭니다 (공통규칙 3.4).
- **어느 제품이 낫다는 판정이나 추천을 넣지 않습니다** (공통규칙 1.4). 제품별 사실만 나란히 보여줍니다.
- 오류
  - 없는 제품 → `404 PRODUCT_NOT_FOUND`
  - `product_ids`가 없거나 3개 이상, 기준 제품이 `product_ids`에 또 들어 있음 → `422 INVALID_REQUEST`

### 4-12. 프로필 조회 `GET /api/profile`

응답 `200`. 입력한 적이 없으면 모든 값이 `null` / `[]`. 오류가 아닙니다 (AC-01).

```json
{
  "nickname": "민트",
  "skin_type": "combination",
  "sensitivity": "sensitive",
  "skin_concerns": ["pore", "acne", "other"],
  "skin_concerns_other": "홍조",
  "updated_at": "2026-12-10T14:00:00+09:00"
}
```

### 4-13. 프로필 저장·수정 `PUT /api/profile`

요청: 4-12와 같은 모양에서 `updated_at` 제외.

응답 `200`: 저장된 프로필 (4-12 모양)

| 필드 | 필수 | 규칙 |
|---|---|---|
| `skin_type` | **예** | 공통규칙 1.5 값. 없으면 `422 INVALID_REQUEST` |
| `sensitivity` | **예** | 공통규칙 1.5 값 (`sensitive`, `normal`, `unknown`). 없으면 `422 INVALID_REQUEST` |
| `nickname` | 아니오 | 앞뒤 공백을 지우고 최대 20자 🔶. 비면 `null`. 넘으면 `422 INVALID_REQUEST` |
| `skin_concerns` | 아니오 | 공통규칙 1.5 코드 목록 (8개 + `other`). 여러 개, 안 골라도 됨(`[]`). 목록에 없는 코드는 `422 INVALID_REQUEST` |
| `skin_concerns_other` | 아니오 | "기타" 직접 입력. `skin_concerns`에 `other`가 있을 때만 저장, 없으면 무시하고 `null`. `other`인데 비어 있으면 `null` (오류 아님). 앞뒤 공백을 지우고 최대 50자 🔶 |

- 프로필 **전체를 건너뛰는 것**은 이 API를 부르지 않는 것입니다 (AC-01). 저장할 때만 필수 항목을 검사합니다.
- 닉네임과 직접 입력 내용은 화면에 그대로 보여주되 HTML로 해석하지 않습니다 (Jinja2 기본 자동 이스케이프 유지).
- 프로필은 분석 결과에 영향을 주지 않습니다 (AC-13). 분석 API는 프로필을 읽지 않습니다.

### 4-14. 프로필 초기화 `DELETE /api/profile`

응답 `204`. 이후 4-12는 모든 값이 `null` / `[]`.

### 4-15. 프로필 선택지 `GET /api/profile/options`

프로필 입력 화면(S-00-1)의 선택지와 한글 라벨입니다. `data/seed`의 프로필 선택지에서 읽습니다.

```json
{
  "skin_type": [ { "code": "dry", "label": "건성" }, { "code": "oily", "label": "지성" }, { "code": "combination", "label": "복합성" }, { "code": "normal", "label": "중성" } ],
  "sensitivity": [ { "code": "sensitive", "label": "민감성" }, { "code": "normal", "label": "일반 피부" }, { "code": "unknown", "label": "잘 모르겠음" } ],
  "sensitivity_help": "새 화장품을 쓰면 따갑거나 화끈거린 적이 있나요? 세안 후나 날씨가 바뀔 때 쉽게 붉어지나요?",
  "skin_concerns": [
    { "code": "acne", "label": "여드름·트러블" }, { "code": "sebum", "label": "피지·블랙헤드" },
    { "code": "dehydration", "label": "속건조" }, { "code": "pigmentation", "label": "잡티·색소침착" },
    { "code": "wrinkle", "label": "주름·탄력" }, { "code": "pore", "label": "모공" },
    { "code": "skin_tone", "label": "피부톤" }, { "code": "dead_skin", "label": "각질" },
    { "code": "other", "label": "기타 (직접 입력)" }
  ]
}
```

- `sensitivity_help`는 읽고 사용자가 직접 고르는 도움말입니다. 답에 따라 자동으로 선택되지 않습니다 (공통규칙 1.5 프로필 규칙).

### 4-16. 기능성 정보 `GET /api/products/{product_id}/functional` — Should (S1)

비교 표의 기능성 태그(3-3 `functional_tags`)는 Must이고 4-11 안에 들어 있습니다. 이 API는 식약처 효능 **원문**과 등록 구분까지 보는 상세용입니다.

```json
{
  "product_id": 330,
  "functional_check_status": "registered",
  "functional_checked_at": "2026-12-08",
  "claims": [
    {
      "functional_category_id": "FT01",
      "function_name": "미백",
      "api_efficacy_text": "피부의 미백에 도움을 준다",
      "registration_status": "reported",
      "active_ingredient": "나이아신아마이드",
      "is_estimated": false,
      "verification_status": "verified",
      "source_id": 12
    }
  ]
}
```

- `functional_category_id`는 부록 B `Functional_Cosmetics_Claim`의 필드 이름이고, 값은 트랙 A 태그 ID(`FT01`~`FT05`)입니다.
- `api_efficacy_text`는 식약처 효능 문구 **원문 그대로**입니다.
- `registration_status`: 공통규칙 1.5 (`reported` 보고 / `reviewed` 심사 / `reported_and_reviewed` 보고+심사)
- `claims`는 `functional_check_status = registered`일 때만 채워집니다. 전성분만 보고 채우지 않습니다 (AC-17).

### 4-17. 근거·출처 상세 `GET /api/evidence/{source_id}` — Should (S3)

```json
{
  "source_id": 12,
  "source_name": "식약처 기능성화장품 보고품목",
  "source_url": "https://...",
  "source_type": "mfds_api",
  "accessed_at": "2026-12-08",
  "notes": null
}
```

- `source_type`: 공통규칙 1.5 (`mfds_api`, `mfds_notice`, `retailer_page`, `brand_page`, ⏸ `literature`, `manual`)
- `source_url`, `accessed_at`이 없는 출처도 있습니다. 없으면 `null`로 보내고 화면에서는 해당 줄을 숨깁니다.

---

## 5. 화면 주소 목록 (`pages.py`)

| 화면 | 메서드·주소 | 하는 일 | 쓰는 service (= JSON API) | 템플릿 | 폴더 | 범위 |
|---|---|---|---|---|---|---|
| S-00 서비스 시작 | `GET /` | 소개, 정책 동의, "로그인 없이 시작" / "로그인". **사용자 쿠키가 있으면 `/vanity`로 이동** | 없음 | `features/profile/start.html` | `profile` | M7 |
| | `POST /start` | 동의 확인 → 비회원 사용자·쿠키 만들기 → `/profile`로 이동 | 없음 (`common/auth.py`) | — | `profile` | M7 |
| S-00-1 프로필 | `GET /profile` | 프로필 입력·수정 화면 | 4-12, 4-15 | `features/profile/profile.html` | `profile` | M6 |
| | `POST /profile` | 저장 후 `/vanity`로 이동 | 4-13 | — | `profile` | M6 |
| | `POST /profile/reset` | 초기화 후 `/profile`로 이동 | 4-14 | — | `profile` | M6 |
| S-01 내 화장대 (메인) | `GET /vanity` | 루틴 3개, 그 외 보유 제품, 회피 성분 칸(자리만), 분석·교체·비교·프로필 입구 | 4-3 | `features/vanity/vanity.html` | `vanity` | M2, M3 |
| | `POST /vanity/{product_id}/delete` | 화장대에서 삭제 후 `/vanity`로 이동 | 4-5 | — | `vanity` | M2 |
| | `POST /routines/{routine_type}/add` | 루틴에 넣은 후 `/vanity`로 이동 | 4-6 | — | `vanity` | M3 |
| | `POST /routines/{routine_type}/{product_id}/remove` | 루틴에서 뺀 후 `/vanity`로 이동 | 4-7 | — | `vanity` | M3 |
| S-01-1 제품 검색·등록 | `GET /search?purpose=vanity&q=` | 결과 카드에 "화장대에 추가" | 4-1 | `features/products/search.html` | `products` | M1, M2 |
| | `POST /vanity/add` | 추가 후 `/vanity`로 이동 | 4-4 | — | `vanity` | M2 |
| S-02 통합 분석 실행 | `POST /analysis/routine` | 분석·저장 후 `/analysis/{analysis_id}`로 **이동** | 4-8 | — | `analysis` | M4 |
| S-02-1 교체할 제품 고르기 | `GET /replace?routine_type=&category=` | ① 루틴 고르기 ② 바꿀 단계 고르기 (둘 다 고르면 ③으로 이동) | 4-3 | `features/analysis/replace.html` | `analysis` | S2 |
| | `GET /search?purpose=replace&routine_type=&category=&q=` | ③ 같은 카테고리 제품만 검색. 카드에 "이 제품으로 바꿔 분석하기" | 4-1 | `features/products/search.html` | `products` | S2 |
| | `POST /analysis/replace` | 분석·저장 후 `/analysis/{analysis_id}`로 이동 | 4-9 | — | `analysis` | S2 |
| S-02 통합 분석 결과 | `GET /analysis/{analysis_id}` | 저장된 결과. 새로고침·뒤로 가기·주소 다시 열기 모두 안전 | 4-10 | `features/analysis/result.html` | `analysis` | M4, M5 |
| S-03 제품 간 비교 — 담기 | `GET /search?purpose=compare&base_product_id=&product_ids=&q=` | 기준 지정·제품 담기, 담은 목록, `비교하기` | 4-1 | `features/products/search.html` | `products` | M8 |
| S-03-1 제품 간 비교 — 표 | `GET /compare?base_product_id=&product_ids=` | 비교 표 | 4-11 | `features/analysis/compare.html` | `analysis` | M8 |

- **검색 화면 하나를 세 곳에서 재사용합니다.** `purpose` 값에 따라 결과 카드의 버튼만 바뀝니다:
  - `vanity` → "화장대에 추가" (S-01-1)
  - `replace` → "이 제품으로 바꿔 분석하기" (S-02-1, `category`로 검색 결과를 거름)
  - `compare` → 기준이 없으면 "기준으로 지정", 있으면 "비교에 담기" (S-03). 기준 포함 3개가 되면 담기 버튼을 숨김
  - `purpose`가 없으면 `compare`로 봅니다.
- 제품 간 비교에서 **지정한 기준과 담은 제품은 주소의 `base_product_id`, `product_ids` 값으로 계속 들고 다닙니다.** 검색어를 바꿔도 유지되고, JavaScript 없이 동작합니다.
- **사용자 쿠키가 없으면** `/` 말고 모든 화면 주소는 `/`(시작)로 보냅니다. 쿠키가 있는 재방문 사용자가 `/`에 오면 `/vanity`로 보냅니다.
- HTML `<form>`은 `GET`과 `POST`만 보낼 수 있어서, 삭제·빼기·초기화는 `POST .../delete`, `.../remove`, `.../reset` 주소를 씁니다.
- **통합 분석은 "실행(POST) → 결과 주소로 이동(GET)" 두 단계**입니다. POST 주소에서 결과 화면을 바로 그리면 새로고침할 때 "양식 다시 제출" 경고가 뜨고 분석이 또 실행되기 때문입니다. FastAPI에서는 `RedirectResponse(url, status_code=303)`로 이동시킵니다.
- 제품 간 비교 표는 아무것도 저장하지 않으므로 `GET` 한 번으로 보여줍니다.
- 결과 화면에서 다른 사람의 결과이거나 없는 결과면 안내 화면에 "분석 결과를 찾을 수 없어요."를 보여줍니다.
- 화면 담당 폴더는 공통규칙 3.1 표를 따릅니다. 메인 화면은 내 화장대(`/vanity`)이고 `home` 폴더는 쓰지 않습니다.
- 오류(`PRODUCT_NOT_FOUND` 등)가 나면 화면 주소는 JSON 대신 **안내 화면**(`frontend/common/components/error.html` 🔶)을 보여줍니다.

### 5-1. 폼 입력칸 이름

템플릿의 `<form>` 안 입력칸 `name`과 `pages.py`가 받는 이름은 **이 표와 똑같이** 씁니다. 이름이 다르면 오류 없이 값이 비어서 저장·분석이 안 됩니다.

**규칙**
- 입력칸 이름은 **JSON API의 필드 이름과 같게** 씁니다 (4장). 화면 주소와 JSON API가 같은 service를 쓰기 때문입니다.
- 여러 개를 고르는 입력(체크박스 등)은 **같은 이름을 여러 번** 보냅니다. 예: `skin_concerns=acne&skin_concerns=pore`. `pages.py`는 목록으로 받습니다.
- 주소에 이미 들어 있는 값(`{product_id}`, `{routine_type}`)은 입력칸으로 다시 보내지 않습니다.
- FastAPI가 폼을 읽으려면 `python-multipart` 패키지가 필요합니다. 백엔드 설치 목록에 넣습니다.

| 화면 주소 | 입력칸 `name` | 입력 종류 | 값 | 비었을 때 |
|---|---|---|---|---|
| `POST /start` | `agree_terms` | 체크박스 | `on` | 같은 화면에 "정책에 동의해야 시작할 수 있어요" |
| `POST /profile` | `nickname` | 한 줄 글자 (최대 20자) | 닉네임 | `null`로 저장 |
| | `skin_type` | 라디오 (하나 선택) | 공통규칙 1.5 `skin_type` 코드 | 같은 화면에 "피부 타입을 골라 주세요" |
| | `sensitivity` | 라디오 (하나 선택) | 공통규칙 1.5 `sensitivity` 코드 | 같은 화면에 "민감도를 골라 주세요" |
| | `skin_concerns` | 체크박스 (여러 개) | 공통규칙 1.5 `skin_concerns` 코드 | `[]`로 저장 |
| | `skin_concerns_other` | 한 줄 글자 (최대 50자) | 직접 입력 내용 | `skin_concerns`에 `other`가 없으면 무시 |
| `POST /profile/reset` | (없음) | 버튼만 | — | — |
| `POST /vanity/add` | `product_id` | 숨김 값 (카드마다) | 제품 번호 | 오류 `INVALID_REQUEST` |
| `POST /vanity/{product_id}/delete` | (없음) | 버튼만 | — | — |
| `POST /routines/{routine_type}/add` | `product_id` | 숨김 값 (그 외 보유 제품 카드마다, 루틴 고르는 버튼 3개) | 제품 번호 | 오류 `INVALID_REQUEST` |
| `POST /routines/{routine_type}/{product_id}/remove` | (없음) | 버튼만 | — | — |
| `POST /analysis/routine` | `routine_type` | 라디오 또는 루틴마다 버튼 | `main` / `sub1` / `sub2` | 오류 `INVALID_REQUEST` |
| `GET /replace` | `routine_type` | 라디오 | 루틴 | ① 루틴 고르기 화면 |
| | `category` | 라디오 (제품이 있는 단계만) | 루틴 단계 값 | ② 단계 고르기 화면 |
| `POST /analysis/replace` | `routine_type`, `category` | 숨김 값 | 고른 루틴·단계 | 오류 `INVALID_REQUEST` |
| | `new_product_id` | 숨김 값 (카드마다) | 새 제품 번호 | 오류 `INVALID_REQUEST` |
| `GET /search` | `q` | 검색창 | 검색어 | 전체 목록 또는 빈 결과 |
| | `purpose` | 숨김 값 | `vanity` / `replace` / `compare` | `compare`로 봄 |
| | `routine_type`, `category` | 숨김 값 (`replace`일 때) | 고른 루틴·단계 | — |
| | `base_product_id` | 숨김 값 (`compare`일 때) | 기준 제품 번호 | 기준 아직 없음 |
| | `product_ids` | 숨김 값 (여러 개, `compare`일 때) | 담은 제품 번호 (최대 2개) | 담은 것 없음 |
| `GET /compare` | `base_product_id` | 숨김 값 | 기준 제품 번호 | 오류 `INVALID_REQUEST` |
| | `product_ids` | 숨김 값 (여러 개) | 담은 제품 번호 (1~2개) | 오류 `INVALID_REQUEST` |
| `POST /auth/logout` | (없음) | 버튼만 | — | — |

- 폼으로 받은 값이 틀렸을 때(`INVALID_REQUEST` 등) 화면 주소는 JSON이 아니라 **같은 화면에 안내 문구**를 보여줍니다.

---

## 6. 화면별 상세 동작

그림으로 된 화면설계서 대신 씁니다. 화면 배치는 공통규칙 4장(모바일 1열, `_macros.html` 부품)을 따릅니다.

| 화면 | 보이는 것 | 버튼·이동 | 빈 상태·예외 |
|---|---|---|---|
| S-00 시작 | 서비스 한 줄 소개, 정책 안내(❓ 문구 미정)와 동의 체크박스 | "로그인 없이 시작" → `POST /start` → `/profile`, "로그인"(Should, 구현 전에는 숨김) | 동의하지 않으면 시작할 수 없음 |
| S-00-1 프로필 | 닉네임(선택), 피부 타입(필수, 하나), 민감도(필수, 하나) + 아래 도움말 "새 화장품을 쓰면 따갑거나 화끈거린 적이 있나요? 세안 후나 날씨가 바뀔 때 쉽게 붉어지나요?", 피부 고민(선택, 여러 개, 8개 + "기타" 직접 입력 칸. "기타"를 체크했을 때만 저장 🔶). "자기보고 정보이며 진단이 아니에요" 안내 | "저장" → `/vanity`, **"건너뛰기" → `/vanity` (항상 가능)**, "초기화" | 필수 항목을 안 고르고 저장하면 같은 화면에 안내 |
| S-01 내 화장대 (메인) | 맨 위 인사("○○님", 닉네임 없으면 생략). **메인 루틴 / 서브 루틴 1 / 서브 루틴 2** (탭 또는 차례로), 각 루틴은 5단계 칸(클렌저 → 토너 → 앰플 → 로션/크림 → 선케어). **그 외 보유 제품** (카테고리별 묶음). 회피 성분 칸(⏸ "준비 중") | 제품 추가 → `/search?purpose=vanity`. 그 외 보유 제품 카드의 "메인에 넣기"/"서브1에 넣기"/"서브2에 넣기". 루틴 칸의 "빼기". 제품 "삭제". 루틴마다 "이 루틴 분석하기" → S-02. "바꿔서 분석해 보기" → `/replace` (Should). "제품 비교하기" → `/search?purpose=compare`. "내 프로필" → `/profile` | 화장대 0개: 첫 제품 등록 안내. 빈 단계: "비어 있음". 루틴 제품 0~1개: 그 루틴의 분석 버튼을 숨기고 "2개 이상 있어야 분석할 수 있어요". 이미 다른 제품이 있는 단계에 넣으려 하면 `ROUTINE_STEP_OCCUPIED` 안내 |
| S-01-1 검색·등록 | 검색창, 결과 카드 | 카드의 "화장대에 추가" → `/vanity` | 결과 없음: "찾는 제품이 아직 등록되지 않았어요.". 이미 있는 제품: "이미 내 화장대에 있어요" 표시 |
| S-02-1 교체할 제품 고르기 (Should) | ① 루틴 3개 중 고르기 ② 그 루틴의 단계 중 고르기(제품이 있는 단계만 누를 수 있음, 지금 제품 A 표시) ③ 같은 카테고리 검색 결과 | "이 제품으로 바꿔 분석하기" → S-02 | 그 루틴에 제품이 없으면 "먼저 루틴에 제품을 넣어 주세요" |
| S-02 통합 분석 결과 | 제목("메인 루틴 분석"). **#1 지금 루틴**: `verdict_badge`, 공통 성분 영역, 기능성 중복 영역(따로), 분석한 제품, 빠진 데이터. (교체했을 때) **#2 A 대신 B를 넣은 루틴**: #1과 같은 구성. **#3 A vs B**: 두 제품 비교 표 (전성분, 기능성 태그, 알레르기, 향료). 맨 아래 데이터·규칙 버전 | "내 화장대로" / "다른 제품으로 바꿔 보기"(Should) | 아래 "결과 화면 문구" 참고. "바꾸세요", "B가 더 낫다" 같은 문구 금지 |
| S-03 제품 간 비교 — 담기 | 검색창, 결과 카드, 위쪽에 지정한 기준 제품과 담은 제품(최대 3칸) | 카드의 "기준으로 지정" / "비교에 담기", 담은 제품 "빼기", "비교하기" → S-03-1 | 기준 없이 비교 불가: "기준 제품을 먼저 골라 주세요". 기준만 있음: "비교할 제품을 1개 이상 담아 주세요". 3개가 차면 담기 버튼 숨김 |
| S-03-1 제품 간 비교 — 표 | 기준 제품 A를 맨 앞 칸에, B·C를 옆에. 항목별 행: 전성분(원문 순서), 기능성 태그·성분명(가나다순, 추정 표시), 알레르기, 향료, 원료적 효능("준비 중"), 회피 성분(⏸ "준비 중") | "다른 제품 담기" → S-03(지금 담은 값 유지), "내 화장대로" | 3-3 "화면 문구" 표대로. 모바일에서 3칸이 좁으면 가로로 밀어 보기 🔶 |

**통합 분석 결과 문구 (공통규칙 1.4의 쓰지 않는 표현을 지킴)**

| 경우 | 문구 예시 |
|---|---|
| `overlap_found` | "루틴 제품끼리 겹치는 성분이 있어요." |
| 공통 성분과 기능성이 **모두** 겹침 | "보유 제품과 성분 및 기능 분류가 겹치는 부분이 있습니다. 추가 구매가 필요한지 다시 확인해 보세요." (공통규칙 1.4) |
| `no_overlap` | "보유 데이터 기준으로 겹치는 성분이 확인되지 않았어요." (모든 성분이 검증됐다는 뜻이 아님을 함께 표시) |
| `partial` | "일부 제품·성분은 정보가 부족해 확인하지 못했어요. 확인한 범위의 결과예요." + 빠진 목록 |
| `pending` | "정보가 부족해 판단을 보류했어요." + 이유 (`not_enough_products`, `routine_empty` 등) |
| #2가 있을 때 | "토너를 ○○에서 △△로 바꾸면 이렇게 돼요." (사실만. "좋아져요", "추천" 금지) |

---

## 7. 이 문서에서 팀이 확인할 것

> **결정표는 [`docs/planning/api-decisions.md`](planning/api-decisions.md)에 있습니다.** 아래 표는 문서 안 위치를 찾을 때 씁니다.

### 7-1. 🔶 이번 판(v0.7)의 제안

화면 인벤토리 v1.0을 API로 옮기면서 새로 정한 것입니다. 이것만 확인되면 v1.0입니다.

| # | 제안 | 위치 |
|---|---|---|
| 1 | 정책 동의를 `User.terms_version`, `terms_agreed_at`에 기록. 비회원 사용자는 동의할 때(`POST /start`) 만들고, 쿠키 없는 화면 접근은 `/`로 보냄 | 1-1, 5 |
| 2 | 루틴 단계에 이미 제품이 있으면 자동으로 바꾸지 않고 `409 ROUTINE_STEP_OCCUPIED`(먼저 빼게 함) | 4-6 |
| 3 | 화장대에서 삭제하면 모든 루틴에서도 빠짐, 루틴에서 빼면 화장대에는 남음 | 4-5, 4-7 |
| 4 | 새로 추가한 제품은 먼저 "그 외 보유 제품"에 들어가고, 루틴에는 따로 넣음 | 4-4 |
| 5 | 통합 분석 #2·#3은 실제 루틴을 바꾸지 않고 계산만 함. 새 제품 B는 화장대에 없어도 되고, 같은 카테고리여야 함 | 4-9 |
| 6 | 제품 간 비교 표는 저장하지 않고 주소(`base_product_id`, `product_ids`)로 다시 만듦 | 4-11, 5 |
| 7 | 닉네임 최대 20자 | 4-13 |
| 8 | 비교 표가 모바일에서 좁으면 가로로 밀어 보기 | 6 |

### 7-2. ❓ 미정 (공통규칙 7장, 정해지면 이 문서를 고침)

| 항목 | 영향받는 곳 |
|---|---|
| 소셜 로그인 제공자(무료 조건), 회원 계정에 이미 데이터가 있을 때 처리 | 1-1 |
| 정책 동의 문구 (수집 항목, 보관 기간) | S-00 |
| 회피 성분 등록 방식 (데이터 담당과 결정) | S-01, S-03-1, 3-3 |
| 트랙 B(원료적 효능) 새 방식 | 3-3 `general_tags`, 3-4 `general_overlap` |
| 향료 괄호 표기(`향료(리모넨…)`) 처리 | 3-3 `fragrance_status` |

---

## 8. 변경 이력

| 버전 | 날짜 | 내용 | 작성 |
|---|---|---|---|
| v0.7 | 2026-12-10 | (추가) 결정표 B-2: 로그인 폴더 `auth/`, 비회원 데이터 회원 이전 확정. 제공자는 무료 조건으로 미정 | M |
| v0.7 | 2026-12-10 | **화면 인벤토리 v1.0 반영:** 메인 = 내 화장대(`/home` 삭제), 정책 동의·`POST /start`·`NO_USER`, 루틴 API(4-6·4-7)와 오류 코드 3개, 화장대 응답을 루틴 3개 + 그 외 보유 제품으로, 통합 분석(4-8 #1, 4-9 #1·#2·#3, `IntegratedResult`·`OverlapReport`), 제품 간 비교 표(4-11, `ProductFacts`, 기준 포함 최대 3개, 향료·원료적 효능 "준비 중"), 새 제품 상세·비교 대상 고르기 화면 삭제, 프로필 필수 항목·닉네임·민감도 도움말, `comparison_scope` 삭제, `vanity_empty`→`routine_empty`. 결정표 B-1 해결 | M |
| v0.6 | 2026-12-10 | 데이터 담당 회신 반영: 4-2에 `functional_check_status`·`functional_checked_at`·`allergens`와 화면 문구, 4-12 `registration_status` 코드·`active_ingredient`·`is_estimated`, 4-13 `source_type` 코드, 7-2 해결 2건 삭제 | M |
| v0.5 | 2026-12-10 | 7-1 제안 10개(결정표 A) 확정: 🔶 표시 삭제, 코드값·필드는 공통규칙 1.5·부록 B로 옮김 | M |
| v0.4 | 2026-12-10 | 분석 결과 저장 방식: 실행(POST) → 결과 주소(`GET /analysis/{id}`)로 이동, 4-14 결과 조회 API·`ANALYSIS_NOT_FOUND` 추가, 본인만 열람 | M |
| v0.3 | 2026-12-10 | 필드 이름을 부록 B에 맞춤(`ingredient_order`, `functional_category_id`, `ingredients_raw` 🔶 표시), 5-1 폼 입력칸 이름 추가, 피부 고민·로그인·메인 폴더·미등록 제품 결정 반영 | M |
| v0.2 | 2026-12-10 | 직접 고르기 비교를 Must로(화장대 밖 제품 포함, 검색 화면 재사용), 화면 담당 폴더를 공통규칙 3.1에 맞춤, 민감도 3단계 반영 | M |
| v0.1 | 2026-12-10 | 초안 작성 | M |
