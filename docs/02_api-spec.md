# 뷰티 아카이브 API 명세서

> 문서 버전: **v5.5** · 4-36 선택 피부 상태 정보 동의 조회·변경 API 및 화장대 다 썼어요/복원 단축 경로 추가 (2026-12-29, M) · 이전: **v5.4** · v2 D10 대체 상품(다른 제품 찾아보기) 탐색 API(4-35) 추가 (2026-12-29, M) · 이전: **v5.3** · v2 V6 뷰티 다이어리(아카이브) API(4-34) 및 제품별 사용 기록(`my_latest_usage_log`, `day_usage_logs`) 연계 (2026-12-29, M) · 이전: **v5.2** · v2 V5 이브의 내 사용 기록 요약(`search_my_usage_logs`, 인텐트 `usage_log_summary`) 및 되묻기 액션(`pick_usage_log_product`) 연동 (2026-12-29, M) · 이전: **v5.1** · v2 V3 제품별 사용 기록 수정 API(4-33) 및 v2 V4 제품 상세(4-2)·비교(4-11·4-18) 내 최근 내 평가(`my_latest_usage_log`) 연동 (2026-12-29, M) · 이전: **v5.0** · v2 V2 다 쓴 제품 기록 남기기 API(4-31·4-32) 및 `user_vanity_product` 완료 상태(`is_finished`, `finished_at`) 추가 (2026-12-29, M) · 이전: **v4.9** · v2 V1 제품별 사용 기록 누적 API(4-28~4-30) 및 `product_usage_log` 스키마 추가 (2026-12-29, M) · 이전: **v4.8** · H-12 온보딩 [선택] 피부 상태 정보 수집·이용 동의(`skin_condition_agreed`) 파라미터 및 사용자 테이블 스키마 동기화 (2026-12-29, M) · 이전: **v4.7** · PRD v6.0 맞춤: 루틴 `day`/`night`/`sub1`/`sub2`·한 단계 여러 제품, 화장대 제품 관리 폼, 제품 등록 요청 4-27 (2026-12-25, M) · 이전: **v4.6** · 이브 제품 화면 밖 비교 `base_product_id`, DB에 없는 제품 질문 (2026-12-21, M) · 이전: **v4.5** · 시작 화면 `?intro=1`, 다시 동의해도 계정 유지 (2026-12-21, M) · 이전: **v4.4** · 이브 live 모드(Gemini) (2026-12-19, M) · 이전: **v4.3** · 이브 이동 버튼 화이트리스트 확정 (2026-12-19, M) · 이전: **v4.2** · 이브 제품 성분 조회: 요청 `target_product_id`, 응답 `must_say`, `pick_product` 버튼 (2026-12-19, M) · 이전: **v4.1** · 이브 비교(`compare_products`): 요청 `compare_product_id`, 되묻기 `ask_back`·`pick_compare` 버튼 (2026-12-19, M) · 이전: **v4.0** · 이브(EVE) 챗봇 API 4-25·4-26 추가, 오류 `CHATBOT_DISABLED` (2026-12-19, M) · 이전: **v3.9** · 비교 상세·교체 복귀 및 다운로드 계약 동기화 (2026-12-18, M) · 이전: **v3.8** · 홈·탐색 분리에 따른 `GET /explore` 라우트 신설, 3줄 요약 문장(`summary`) 필드 추가, 화면별 넘기는 값 갱신 (2026-12-17, M) · 이전: **v3.7** · 5장 목적별 등록·교체 검색 데이터·구현 현황 동기화 (2026-12-16, M) · 이전: **v3.6** · 3-4에 결과 화면용 값 설명 추가, 6장 결과 화면 순서 (API 응답은 그대로, 2026-12-16, M) · 이전: **v3.5** · 제품 카드·검색·상세에 `clean_name` 추가 (H-10·J-9, 2026-12-15, M) · 이전: **v3.4** · 3-3 `general_tags`에 성분마다 문헌 근거 요약 `evidences` (태그 B 근거를 MVP 화면에, 2026-12-14, M) · 이전: v3.3 3-3·3-4·3-5 기능성 고시 성분을 식약처 기능성 데이터의 주성분 기준으로 (11개 → 28개, 2026-12-14, M) · 이전: v3.2 5-2 홈 검색에서 성분도 찾기 `ingredient_items`, 4-23 흔한 이름 짝 목록·자동 바꿈 규칙, 5-2 홈 검색 제품 결과에 성분이 든 제품 (S9, 2026-12-14, M) · 이전: v3.1 3-3 기능성 태그에 식약처 번호·SPF·PA (J-2 ⑦, 2026-12-14, M) · v3.0 3-3 `general_tags` 태그 B 채움 (MVP M11, planning/06 v0.3, 2026-12-14, M) · v2.9 Should S9 성분 조회 3-5·4-23·4-24·5장 (H-8, 2026-12-14, M) · v2.8 5-3 구현 현황을 12-13 기준으로(2026-12-13, M) · v2.7 4-9 루틴 분석 #2·#3을 Must(M10)로 · v2.6 4-9 루틴 분석 #2·#3 서버 만듦 · v2.5 3-4 루틴 분석 판정 기준 바꿈(결정표 J1, `functional_overlap` 계산) · v2.4 3-3 `oil_ingredients` 오일류 4줄(J-6) · v2.3 루틴 분석 #3에도 `shared_ingredient_ids`(2026-12-13, M) · v2.2 이름 규칙: 기능은 "루틴 분석 #1~#3"·"제품 간 비교", "통합 분석"은 탭 이름(2026-12-13, M) · 이전: v2.1 홈·제품 상세 화면 주소와 동의 후 홈 이동(H-6, 2026-12-13) · v2.0 제품 간 비교 표 필드 추가(2026-12-13), v1.9 회원·비회원 피부 프로필 정책(2026-12-12), v1.8 화면설계서 v3.3 기준 화면 연결 동기화(2026-12-11) · 최초 작성: M · 이번 기록: M 대행(H 담당 업무) · 서버 코드 검토: M 확인 필요
> 함께 볼 문서: [`docs/01_공통규칙.md`](01_공통규칙.md) (코드값 1.5, 응답 규칙 3.4, 부록 A~D) · [`docs/planning/02_screen-design.md`](planning/02_screen-design.md) (화면 구성·흐름 원본) · [`docs/planning/01_mvp-scope.md`](planning/01_mvp-scope.md) (Must/Should)
>
> **표시**
> - 🔶 **제안**: 팀 확인 전의 새 제안. v1.0에서는 남은 것이 없습니다. 이후 바꿀 때 새 제안에 붙입니다.
> - ❓ **미정**: 공통규칙 7장의 미결 사항이라 비워 둔 것. 정해지기 전에는 구현하지 않습니다.
> - ⏸ **보류**: 트랙 B. 구현하지 않습니다.
> - `Must` / `Should`: `01_mvp-scope.md`의 범위 구분

이 문서가 정해지면 프론트 담당과 백엔드 담당은 각자 AI에게 "`docs/02_api-spec.md`대로 만들어줘"라고 시킬 수 있습니다. 코드가 생긴 뒤에는 FastAPI가 자동으로 만드는 `/docs` 화면이 이 문서와 같은지 확인합니다. 둘이 다르면 이 문서를 먼저 고치고 팀에 알립니다.

---

## 1. 전체 구조

이 서비스는 **서버가 화면(HTML)을 만들어 보내는 방식**입니다 (공통규칙 4.1). 그래서 주소가 두 종류입니다.

| 종류 | 주소 모양 | 돌려주는 것 | 만드는 파일 | 누가 쓰나 |
|---|---|---|---|---|
| **화면 주소** | `/vanity`, `/compare/42` | 완성된 HTML 화면 | `backend/features/<기능>/pages.py` + `frontend/` 템플릿 | 사용자 브라우저 |
| **JSON API** | `/api/vanity`, `/api/compare` | JSON 데이터 | `backend/features/<기능>/routes.py` | `/docs` 확인, 테스트, 꼭 필요한 작은 JS |

```text
브라우저 ──(화면 주소)──> pages.py ──┐
                                      ├──> service.py ──> repository.py ──> DB
/docs·테스트 ──(JSON API)──> routes.py ──┘
```

- **두 주소는 같은 `service.py` 함수를 부릅니다.** 그래서 JSON API의 응답 모양(4~7장)이 곧 **템플릿이 받는 데이터 모양**입니다. 예를 들어 루틴 분석 화면 템플릿은 4-8의 `IntegratedResult`를 그대로 받아 그립니다.
- **버튼 동작은 HTML `<form>`으로 처리합니다.** 화장대 추가·삭제, 루틴 넣기·빼기, 프로필 저장, `분석하기`가 해당돼요. JavaScript 없이 동작하고, 처리 후 다음 화면으로 이동시킵니다(5장). 입문자가 가장 실수하기 어려운 방식입니다.

### 1-1. "누구의" 화장대·프로필인가

**결정 (2026-12-10): 비회원으로 모든 기능을 쓸 수 있고, 원하면 소셜 로그인도 할 수 있습니다.**

| 사용자 | 어떻게 알아보나 | 쓸 수 있는 기능 |
|---|---|---|
| 비회원 | 시작 화면에서 **정책에 동의하고 "동의하고 시작하기"를 누르면** 서버가 비회원 사용자를 만들고, **추측할 수 없는 임의 문자열(토큰)**을 브라우저 쿠키에 저장 | 핵심 기능 전부 (제품 검색·등록, 화장대, 루틴, 기본 성분 분석, 제품 비교). **피부 프로필은 회원 전용** |
| 소셜 로그인 회원 | 소셜 로그인 후 서버가 로그인 상태를 쿠키(세션)에 저장 | 전부 (핵심 기능 + 피부 프로필 저장·수정·초기화) + 다른 기기에서도 같은 화장대 |

- **API 주소에는 사용자 번호를 넣지 않습니다.** `/api/users/3/vanity`가 아니라 `/api/vanity`처럼 씁니다. 회원이든 비회원이든 주소와 응답 모양은 같습니다.
- "지금 요청한 사람"은 `backend/common/`의 함수 하나(`get_current_user_id()`)가 알아냅니다. 순서:
  1. 로그인 상태면 → 그 회원의 `user_id`
  2. 아니고 비회원 쿠키가 있으면 → 그 비회원의 `user_id`
  3. 둘 다 없으면 → `None`. 화면 주소는 시작 화면(`/`)으로 보내고, JSON API는 `401 NO_USER`
- 비회원 사용자는 시작 화면의 `POST /start`(정책 동의)에서만 만듭니다. 이때 `User.terms_version`(동의한 정책 버전)과 `terms_agreed_at`(동의 시각)을 저장합니다. 정책 동의와 **만 14세 이상 확인** 두 체크가 모두 있어야 만듭니다 (화면설계서 2-6-1). 만 14세 확인은 따로 저장하지 않고 동의 기록에 포함된 것으로 봅니다.
  - `[선택] 피부 상태 정보 수집·이용 동의`(`skin_condition_agreed`)는 선택 항목이며, 체크 시 `1`과 동의 시각(`skin_condition_agreed_at`)을 저장하고, 미체크 시 `0`으로 저장합니다 (H-12). 미동의 시에도 시작 및 일반 기능·다이어리 저장은 허용되며 다이어리의 피부 상태 정보(`skin_conditions`) 저장만 격리 차단됩니다.
- **회원 가입 및 데이터 승격 (In-place Upgrade, 12-12 확정)**:
  - 비회원이 소셜 로그인(카카오)으로 신규 가입할 때, 새로운 `user_id`를 만들지 않고 **기존 `app_user` 레코드 자체를 회원으로 승격**합니다 (`UPDATE app_user SET user_type='member', guest_token=NULL, social_provider=:p, social_user_id=:sid WHERE user_id=:guest_user_id`).
  - `user_id`가 유지되므로 화장대(`user_vanity_product`), 루틴(`user_routine_item`), 분석 이력(`analysis_run`), 비교 이력(`comparison_run`), 피부 프로필 및 피부 고민 동의 시각(`user_profile.skin_concerns_agreed_at`)을 복사하거나 이동할 필요 없이 **완벽하게 보존**됩니다.
  - 이미 가입된 기존 소셜 계정으로 로그인한 경우, 비회원 데이터는 덮어쓰거나 합치지 않고 기존 회원 계정으로 로그인하며 비회원 쿠키는 삭제합니다.

- 쿠키에는 `user_id` 숫자를 그대로 넣지 않습니다. 숫자만 바꾸면 남의 화장대를 볼 수 있기 때문입니다. `HttpOnly`로 설정합니다.
- **비회원 쿠키 (✅ 2026-12-11 M):** 이름 `ba_guest`, 값은 추측할 수 없는 임의 문자열(토큰), 유지 기간 1년(보관 기간이 "지울 때까지"라서), `SameSite=Lax`, 배포(`APP_ENV=production`)에서만 `Secure`. **DB의 `guest_token`에는 쿠키 값을 그대로 두지 않고 SHA-256으로 바꾼 값을 저장합니다** (DB가 새어 나가도 쿠키를 만들 수 없게). 쿠키는 있는데 그 사용자가 DB에 없으면(전체 지우기·DB 다시 만들기 뒤) 처음 온 사람으로 봅니다. 코드: `backend/common/auth.py`
- 개발할 때도 1번 사용자로 보는 임시 규칙은 쓰지 않습니다 (12-11 없앰). 개발 중에도 시작 화면에서 동의해야 다른 화면에 들어갈 수 있습니다. 템플릿만 볼 때는 `/dev/preview`를 씁니다 (5-2).

**사용자 테이블** (공통규칙 부록 B `User`)

| 필드 | 설명 |
|---|---|
| `user_id` | 번호 |
| `user_type` | `guest`(비회원) / `member`(회원) |
| `guest_token` | 비회원 쿠키 토큰을 SHA-256으로 바꾼 값 (회원은 `null`) |
| `social_provider` | `kakao`, `google` 등 (비회원은 `null`) |
| `social_user_id` | 소셜 서비스가 준 사용자 ID |
| `terms_version` | 동의한 정책 버전 (예: `2026-12-10`) |
| `terms_agreed_at` | 정책에 동의한 시각 |
| `skin_condition_agreed` | 선택 피부정보 동의 여부 (0: 미동의, 1: 동의, H-12) |
| `skin_condition_agreed_at` | 선택 피부정보 동의 일시 (ISO-8601, H-12) |
| `created_at` | 만든 시각 |

- 개인정보는 최소한만 받습니다. 소셜 서비스의 사용자 ID만 저장하고, 이름·이메일·전화번호는 저장하지 않습니다. 프로필의 닉네임은 사용자가 원할 때만 입력합니다.
- 정책 동의 문구는 화면설계서 2-6-1에 확정되어 있습니다 (12-10, 문구 버전 `2026-12-10`). 문구를 바꾸면 `terms_version`을 새 날짜로 올리고 다시 동의를 받습니다.
- 보관 기간은 "사용자가 지울 때까지"입니다. 자동 삭제는 하지 않습니다. 사용자는 4-22 "내 정보 전체 지우기"로 언제든 모두 지울 수 있습니다.

**로그인 주소** (화면 주소, JSON API 아님)

| 주소 | 하는 일 |
|---|---|
| `GET /auth/login/{provider}` | 소셜 로그인 화면으로 보냄 |
| `GET /auth/callback/{provider}` | 소셜 로그인 후 돌아오는 주소. 이미 가입한 회원이면 로그인, 시작 화면에서 동의한 비회원이면 그 기록을 회원으로 올림. 둘 다 아니면 회원을 만들지 않고 `/`(시작)로 보냄(동의 없는 가입 막기, 정책 P1·P2). 그다음 `return_to`(없거나 허용되지 않은 주소면 `/home`)로 이동. 배포에서는 진짜 카카오 연결 전까지 "준비 중" 안내, 제공자는 `kakao`만 (H-4 검토) |
| `POST /auth/logout` | 로그아웃 후 `/`로 이동 |

**12/15 범위: 소셜 로그인은 Should** (12-10 확정, 비회원 기능은 Must)

**12-10 확정**
- 로그인 코드는 `backend/features/auth/`에 둡니다 (화면 템플릿이 필요하면 `frontend/features/auth/`).
- 소셜 로그인 제공자는 **카카오**입니다 (`{provider}` = `kakao`). 구글·네이버는 MVP 이후. 카카오 키는 `.env`에만 넣습니다.
- 비회원으로 쓰던 화장대·루틴·프로필은 로그인할 때 회원 계정으로 **옮깁니다** (처음 로그인해 회원이 새로 만들어질 때). 옮긴 뒤 비회원 쿠키는 지웁니다.

**MVP 이후**
- 이미 있는 회원 계정으로 로그인할 때 비회원 데이터 처리. 방향: 기존 회원이면 비회원 데이터를 쓰지 않고 회원 데이터를 씀. MVP에서는 비회원 기능을 먼저 만들므로 정하지 않습니다.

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

- 화면이 다음 행동을 정하는 데 필요한 오류만 `error.details`를 함께 보냅니다 (지금은 `ROUTINE_STEP_OCCUPIED`만, 4-6). 나머지 오류는 `details`가 없습니다.

| `code` | HTTP 상태 | 언제 | 화면 안내 예시 |
|---|---|---|---|
| `PRODUCT_NOT_FOUND` | 404 | 없는 `product_id`를 요청함 | 등록되지 않은 제품입니다. |
| `USAGE_LOG_NOT_FOUND` | 404 | 없는 `log_id`의 사용 기록을 삭제하려 하거나 타인의 기록임 | 사용 기록을 찾을 수 없어요. |
| `INGREDIENT_NOT_FOUND` | 404 | 없는 `ingredient_id`를 요청함 (4-24, Should S9) | 등록되지 않은 성분이에요. |
| `ALREADY_IN_VANITY` | 409 | 이미 화장대에 있는 제품을 또 추가함 (AC-03) | 이미 내 화장대에 있는 제품이에요. |
| `NOT_IN_VANITY` | 404 | 화장대에 없는 제품을 삭제하거나 루틴에 넣으려 함 | 내 화장대에 없는 제품이에요. 먼저 화장대에 추가해 주세요. |
| `NOT_IN_ROUTINE` | 404 | 그 루틴에 없는 제품을 빼려 함 | 이 루틴에 없는 제품이에요. |
| `ROUTINE_STEP_OCCUPIED` | 409 | ⏸ v4.7부터 서버가 보내지 않음 (한 단계 여러 제품, PRD v6.0). 옛 화면 호환용으로 코드만 남김. 옛 설명: 그 단계에 다른 제품이 있는데 `replace`가 `true`가 아님 | 메인 루틴 토너 자리에 '토너 X'가 있어요. '토너 Y'로 바꿀까요? [바꾸기] [취소] (화면설계서 2-7) |
| `CATEGORY_NOT_IN_ROUTINE` | 422 | 루틴 5단계에 없는 카테고리 제품을 루틴에 넣으려 함 | 이 제품은 루틴 단계에 넣을 수 없어요. 그 외 보유 제품으로 보관돼요. |
| `NO_USER` | 401 | 사용자 쿠키가 없음 (시작 화면에서 동의하기 전) | 처음 화면에서 시작해 주세요. |
| `INVALID_REQUEST` | 422 | 요청 값 형식이 틀림 (FastAPI 자동 검사 결과도 이 모양으로 바꿔서 보냄) | 입력한 값을 다시 확인해 주세요. |
| `ANALYSIS_NOT_FOUND` | 404 | 없는 분석 결과, 또는 **다른 사람의** 분석 결과를 요청함 (둘을 구분하지 않음) | 분석 결과를 찾을 수 없어요. |
| `COMPARISON_NOT_FOUND` | 404 | 없는 비교 기록, 또는 **다른 사람의** 비교 기록을 요청함 | 비교 기록을 찾을 수 없어요. |
| `ANALYSIS_FAILED` | 500 | 분석 중 예상하지 못한 문제가 생김 | 분석 중 문제가 생겼어요. 잠시 후 다시 시도해 주세요. |
| `CHATBOT_DISABLED` | 503 | 이브 챗봇을 끈 상태(`CHATBOT_MODE=off`)에서 질문함 (4-25) | 이브가 지금은 쉬고 있어요. 잠시 후 다시 열게요. |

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
  "clean_name": "글리코릭 애시드 7% 엑스폴리에이팅 토너",
  "brand": "디오디너리",
  "category": "toner",
  "volume": "240ml",
  "price": 16900,
  "image_url": "https://image.oliveyoung.co.kr/...",
  "verification_status": "verified"
}
```

- `clean_name`은 데이터 담당자가 판촉 문구·브랜드 접두어·용량을 뺀 순수 상품명입니다 (데이터 약속 v0.13 3-1). 검색·상세 응답의 `ProductSummary`에 포함됩니다. 원래 `product_name`도 유지합니다. 예전 저장 기록에는 없어 `null`이며, 화면에서는 `clean_name`이 없으면 `product_name`을 씁니다.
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

제품 정보(4-2), 제품 간 비교 표(4-11)의 칸 하나, 루틴 분석 #3의 칸 하나가 모두 이 모양입니다. **판정은 들어 있지 않고 데이터에 있는 사실만** 담습니다.

```json
{
  "product": { "...ProductSummary...": "" },
  "product_version": "2026-12-08",
  "ingredients_raw": "정제수, 글라이콜릭애씨드(7%), 다마스크장미꽃수, 향료, ...",
  "ingredients": [
    { "ingredient_order": 1, "raw_ingredient_name": "정제수", "ingredient_id": 1, "standard_name": "정제수", "mapping_status": "mapped", "is_functional_ingredient": false },
    { "ingredient_order": 2, "raw_ingredient_name": "글라이콜릭애씨드(7%)", "ingredient_id": 57, "standard_name": "글라이콜릭애씨드", "mapping_status": "mapped", "is_functional_ingredient": false },
    { "ingredient_order": 3, "raw_ingredient_name": "나이아신아마이드", "ingredient_id": 7, "standard_name": "나이아신아마이드", "mapping_status": "mapped", "is_functional_ingredient": true },
    { "ingredient_order": 4, "raw_ingredient_name": "○○추출물", "ingredient_id": null, "standard_name": null, "mapping_status": "unconfirmed", "is_functional_ingredient": false }
  ],
  "functional_check_status": "registered",
  "functional_checked_at": "2026-12-08",
  "functional_tags": [
    { "function_id": "FT01", "function_name": "미백", "ingredient_names": ["나이아신아마이드"], "is_estimated": false, "source_id": 12, "mfds_report_nos": ["2025015075", "2026033308"], "spf": null, "pa": null },
    { "function_id": "FT02", "function_name": "주름 개선", "ingredient_names": ["아데노신"], "is_estimated": true, "source_id": 12, "mfds_report_nos": ["2025015075"], "spf": null, "pa": null },
    { "function_id": "FT03", "function_name": "자외선 차단", "ingredient_names": [], "is_estimated": false, "source_id": 12, "mfds_report_nos": ["2026006149"], "spf": "50+", "pa": "++++" }
  ],
  "allergens": [
    { "allergen_id": 3, "allergen_name": "리날룰", "raw_ingredient_name": "리날룰" }
  ],
  "fragrance_status": "listed",
  "fragrance_names": ["향료"],
  "oil_ingredients": { "oil": ["스쿠알란", "호호바씨오일"], "essential_oil": ["라벤더오일"], "silicone": ["다이메티콘"], "solubilizer": [] },
  "general_tags": [
    { "function_id": "GT01", "function_name": "보습", "ingredient_names": ["소듐하이알루로네이트", "판테놀"],
      "evidences": [
        { "raw_ingredient_name": "소듐하이알루로네이트", "evidence_summary": "히알루론산의 나트륨염. … (리뷰: Dermatoendocrinol 2012;4(3):253-258)." },
        { "raw_ingredient_name": "판테놀", "evidence_summary": "프로비타민B5(덱스판테놀)로 … (리뷰: J Dermatolog Treat 2017;28(8):766-773)." }
      ] },
    { "function_id": "GT02", "function_name": "피부장벽", "ingredient_names": ["판테놀"],
      "evidences": [ { "raw_ingredient_name": "판테놀", "evidence_summary": "…" } ] }
  ],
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
| `functional_tags[].ingredient_names` | 그 태그의 기능성 인정 성분 (`Functional_Cosmetics_Claim.active_ingredient`). **가나다순**으로 정렬해서 보냄. 인정 성분을 확인할 수 없어 빈칸이면 `[]` → 화면은 **태그만** 보여 줌 (J-5, 데이터 약속 v0.9 3-4) |
| `functional_tags[].is_estimated` | `true`면 인정 성분을 전성분과 고시 성분 대조로 추정한 값. 화면에 "추정" 표시. **성분명이 `[]`이면 항상 `false`** (추정은 성분명에 붙는 표시, J-5) |
| `functional_tags[].mfds_report_nos` | 🆕 v3.1 (J-2 ⑦). 그 기능성 줄의 **식약처 보고번호·심사 품목번호** 목록 (`Functional_Cosmetics_Claim.mfds_report_no`, 데이터 약속 3-4). 원본에 여러 개면 `\|`로 나눠 목록으로 보냄. 없으면 `[]`. 예전에 저장한 비교 기록도 `[]` |
| `functional_tags[].spf`, `functional_tags[].pa` | 🆕 v3.1 (J-2 ⑦). 자외선 차단(FT03) 줄의 SPF(예 `50+`)·PA(예 `++++`) **원본 그대로**. 다른 태그나 값이 없으면 `null` |
| `allergens` | 전성분에서 **이름이 정확히 일치해** 찾은 식약처 고시 알레르기 유발 성분 (`Product_Allergen`). 못 찾으면 `[]` |
| `ingredients[].is_functional_ingredient` | 🆕 v2.0. 그 성분이 **식약처 기능성 고시 성분**인지. **v3.3부터 목록은 데이터 기준**: 식약처 기능성 데이터의 주성분(`active_ingredient`)에 나온 성분, 공통규칙 2.5 (12-14 seed 기준 28개, 예전 손으로 적은 11개에서 바꿈). 표준 이름·다른 표기와 띄어쓰기만 빼고 같으면 같은 성분, 취소(`rejected`) 줄은 뺌. 미연결 성분은 `false`. 비교 표 전성분의 기능성 강조, 루틴 분석 🟠 고시 성분 겹침, 성분 검색·상세 표시에 같은 목록을 씀 |
| `fragrance_status` | 향료 표기 (공통규칙 1.5, 2.5.2): `listed` / `not_listed` / `unknown`. **v2.0: 표준 성분 `향료`(23번)에 연결된 성분이 있으면 `listed`** (결정표 J4 c) |
| `fragrance_names` | 🆕 v2.0. 23번 `향료`로 연결된 성분의 **전성분 원문 이름** 목록, 원문 순서. 예: `["조합향료"]`, `["향료(0.05%)"]`. `listed`가 아니면 `[]` |
| `oil_ingredients` | 🆕 v2.4 (J-6). 오일류 **4줄**: `oil` 오일/유지 · `essential_oil` 에센셜 오일 · `silicone` 실리콘 · `solubilizer` 가용화제 (공통규칙 1.5 `oil_type`). 줄마다 그 종류 성분의 **전성분 원문 이름** 목록, 원문 순서, 같은 성분은 한 번. 없으면 `[]`. **전성분이 없는 제품은 `null`**. 예전에 저장한 비교 기록에는 이 필드가 없어 `null`로 읽음 |
| `general_tags` | 🆕 v3.0 트랙 B(원료적 효능, MVP M11). **데이터 담당 검토가 끝난(`verified`) 성분-태그만** (공통규칙 2.4). 태그 번호 순(GT01 보습 · GT02 피부장벽 · GT03 진정 · GT04 피지 · GT05 각질), 태그마다 `ingredient_names` = 그 태그가 붙은 성분의 **전성분 원문 이름**, 원문 순서, 같은 성분은 한 번. 붙은 태그가 없으면 `[]`, **전성분이 없는 제품은 `null`**. 예전에 저장한 비교 기록에는 `null`로 남아 있음. "성분에 연구가 있다"는 정보이고 제품 효과가 아님 (공통규칙 1.4). 🆕 v3.4 `evidences` = 성분마다 `{raw_ingredient_name, evidence_summary}`, `ingredient_names`와 같은 순서·같은 개수. `evidence_summary`는 데이터 담당이 쓴 **그 태그의** 논문 요약과 출처(저널·PMID) 원문 그대로 (데이터 약속 3-9). 같은 성분이 두 태그에 있으면 태그마다 그 태그의 근거. v3.4 전에 저장한 비교 기록에는 `evidences`가 없어 `[]`로 읽음 |
| `my_latest_usage_log` | 🆕 v5.1 (v2 V4). 로그인 사용자의 해당 제품 가장 최근 사용 기록 (`{log_id, rating, repurchase_intent, feel_tags, recorded_date, season, memo, created_at, updated_at}`). 기록이 없거나 비로그인이면 `null`. 제품 상세 및 비교 표에 노출 (분석·비교 결과 자체는 바뀌지 않음) |

- 회피 성분은 등록 방식이 정해지지 않아 필드를 두지 않습니다 (공통규칙 7장). 화면에는 자리만 둡니다.
- 전성분이 없는 제품은 `ingredients_raw: null`, `ingredients: []`, `allergens: []`, `fragrance_status: "unknown"`, `fragrance_names: []`입니다 (오류 아님).
- **오일류**는 v2.4부터 `oil_ingredients` 4줄로 보냅니다 (12-13 M 결정, 데이터 약속 v0.10 3-11·3-12). "들어 있다"는 사실만 보여 주고 좋다·나쁘다는 쓰지 않습니다 (공통규칙 1.4). 에센셜 오일은 보습 오일이 아니라 향을 내는 원료라 따로 둡니다.
- **함량**은 따로 필드를 두지 않습니다. `raw_ingredient_name`에 원문 그대로 들어 있습니다 (예: `글라이콜릭애씨드(7%)`). 계산·추정하지 않습니다.

**화면 문구 (공통규칙 1.4, 1.5, 2.5.1, 2.5.2)**

| 경우 | 문구 |
|---|---|
| `functional_check_status = registered` | 기능성 태그와 성분명 표시 (예: "미백 · 나이아신아마이드") |
| `functional_check_status = not_registered` | "기능성 보고·심사 내역 없음 (2026-12-08 기준)" (`functional_checked_at` 사용) |
| `functional_check_status = unconfirmed` | "기능성 여부를 아직 확인하지 못했어요." **"기능성 아님"으로 쓰지 않음** |
| `is_estimated = true` | 성분명 옆에 "(추정)". 성분명이 `[]`(인정 성분 빈칸)이면 서버가 `false`로 보내므로 **태그만** 보여 줌 (J-5) |
| `functional_tags[]`의 `spf`·`pa`·`mfds_report_nos` (v3.1) | 태그 뒤에 이어서: "자외선 차단 · SPF50+ PA++++ · 식약처 보고번호 2026006149" (번호가 여러 개면 쉼표로). 값이 없는 것은 그 부분만 빼요. **"식약처 인증·보증"으로 쓰지 않음** (보고·심사 기록이 있다는 사실만) |
| `allergens`가 있음 | "식약처 고시 알레르기 유발 성분 표시: 리날룰, 벤질알코올" |
| `allergens`가 `[]` | "전성분 표기에서 고시 알레르기 유발 성분을 찾지 못했어요. 일정 함량 이하는 표기되지 않을 수 있어요." **"없음", "안전"으로 쓰지 않음** |
| `fragrance_status = listed` | "향료 표기 있음 · " + `fragrance_names`를 쉼표로 (예: "향료 표기 있음 · 조합향료"). 원문 그대로, 표준 이름으로 바꾸지 않음 (v2.0) |
| `fragrance_status = not_listed` | "향료 표기 없음" **"향료 프리", "무향"으로 쓰지 않음** |
| `fragrance_status = unknown` | "전성분 정보가 없어 확인할 수 없어요." |
| `general_tags`에 태그가 있음 (v3.0) | 태그마다 "○○ 관련 연구가 있는 성분 · " + `ingredient_names`를 쉼표로 (예: "보습 관련 연구가 있는 성분 · 소듐하이알루로네이트, 판테놀"). 묶음 위나 아래에 안내 한 줄 **"연구가 있는 성분이에요. 제품 효과를 뜻하지 않아요."** "효과 있어요·좋아요"는 쓰지 않음 (planning/06 #4). 기능성(트랙 A)과 다른 칸으로 (AC-15) |
| `general_tags[].evidences` (v3.4) | 성분 이름을 누르면(또는 "근거 보기") 펼쳐서 **"연구 요약"** 제목 아래 `evidence_summary`를 원문 그대로. 처음부터 펼쳐 두지 않음. 펼친 곳에도 안내 **"논문 내용을 옮긴 것이에요. 이 제품으로 한 연구가 아니에요."** 요약을 "이 제품은 ~해요"로 바꿔 쓰지 않음 (공통규칙 1.4). `evidences = []`(예전 비교 기록)이면 "근거 보기"를 두지 않음 |
| `general_tags = []` (v3.0) | "검토된 원료적 효능 성분이 없어요." **"효능 없음"으로 쓰지 않음** |
| `general_tags = null` | 전성분이 없으면 "전성분 정보가 없어 확인할 수 없어요.", 예전 비교 기록이면 "원료적 효능 정보가 없는 기록이에요." |
| `oil_ingredients` 줄에 이름이 있음 (v2.4) | 줄 이름 + 원문 이름을 쉼표로. 줄 이름: "오일/유지", "에센셜 오일", "실리콘", "가용화제" (예: "실리콘 · 다이메티콘, 사이클로펜타실록세인") |
| `oil_ingredients` 줄이 `[]` (v2.4) | "표기 없음". **"무실리콘", "오일 프리"로 쓰지 않음** (전성분 표기만 본 사실) |
| `oil_ingredients = null` (v2.4) | "전성분 정보가 없어 확인할 수 없어요." |
| 비교 표 전성분 색칠 (v2.0) | 제품 간 전체 비교표·다운로드에서 `is_functional_ingredient = true` → **진한 파란색 + 굵게**. `shared_ingredient_ids`의 `ingredient_id` → **옅은 회청색 배경**. 둘 다면 두 표시를 함께 적용. 반복 배지 없이 표 아래에 설명하며 순서는 원문 그대로 (화면설계서 8-10, 12-18 사용자 요청). |

**제품 비교표의 간결한 표시 예외 (v3.9, 화면설계서 8-10)**
- 알레르기·향료·오일류는 O + 성분명 / X(표기 없음) / 확인 중(정보 부족)으로 표시하며 표기 한계는 표 아래에 설명해요. 전성분이 없는 경우를 X로 쓰지 않아요.
- 원료적 효능은 5개 항목을 고정 표시해요. `general_tags = []`는 검토된 성분 없음(X), `null` 또는 필드 없음은 확인 중이에요. 기능성(식약처)과 분리해요.
- 전체 비교표에서는 성분명을 굵게 한 번, [근거 자세히 보기] 안에는 근거 원문만 표시해요. 위 표의 연구 고지는 제품마다 반복하지 않고 표 아래 한 번 표시해요. 제목 옆 바로가기를 눌렀을 때와 HTML 다운로드에서는 모든 연구 토글을 펼쳐요.

### 3-4. `OverlapReport` (루틴 중복 분석 한 덩어리)

루틴 분석 #1(지금 루틴)과 #2(바꾼 루틴)가 같은 모양을 씁니다.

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
  "functional_overlap": {
    "status": "partial",
    "items": [
      { "function_id": "FT01", "function_name": "미백", "product_ids": [101, 102], "source_ids": [12, 13] }
    ],
    "ingredients": [
      { "ingredient_id": 41, "standard_name": "나이아신아마이드", "product_ids": [101, 102],
        "raw_names": [ { "product_id": 101, "raw_ingredient_name": "나이아신아마이드" },
                       { "product_id": 102, "raw_ingredient_name": "나이아신아마이드(5%)" } ] }
    ]
  },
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
| `common_ingredients` | **공통 성분.** 같은 `ingredient_id`를 가진 제품 목록 (AC-04, AC-14). 2개 이상 제품에 있는 성분만. **🆕 v2.5: 판정(`result_status`)에는 쓰지 않음.** 화면은 아래에 접어서 보여 줌 |
| `functional_overlap` | **🆕 v2.5 기능성 중복 = 판정 기준 (결정표 J1, Must).** `items`: 같은 기능성 태그(FT01~FT05)가 2개 이상 제품에 있음 / `ingredients`: 같은 기능성 고시 성분(공통규칙 2.5, v3.3부터 식약처 기능성 데이터의 주성분 기준)이 2개 이상 제품에 있음. 둘 다 **제품 수 많은 순** (태그는 `function_id` 순, 성분은 가나다순) |
| `general_overlap` | **트랙 B는 루틴 분석에서 세지 않아** 항상 `null` (12-14 planning/06 #2, 공통규칙 2.4). 제품마다의 태그 B는 3-3 `general_tags`로 봄 |
| `missing` | 빠진 데이터 목록 (`MissingItem`). 비어 있지 않으면 화면에 반드시 보여줌 (AC-09) |

`functional_overlap` 안의 값 (v2.5)

| 필드 | 설명 |
|---|---|
| `items[].function_id`·`function_name` | 겹친 기능성 태그 |
| `items[].product_ids` | 그 태그가 있는 제품 (2개 이상) |
| `items[].source_ids` | 태그 근거 출처 번호 |
| `ingredients[].ingredient_id`·`standard_name` | 겹친 고시 성분 (표준 성분 기준) |
| `ingredients[].raw_names` | 제품별 **전성분 원문 이름** (함량 괄호 그대로). 화면에 "나이아신아마이드(5%)"처럼 보여 줌 |

- 기능성 태그는 **검토 끝난(`verified`) 줄만** 셉니다 (결정표 J1·J-4 답 B). 서버 설정 `FUNCTIONAL_TAGS_VERIFIED_ONLY`(`backend/config.py`). 데이터 담당 검토(M-13)가 12-14 오전까지 안 끝나면 발표판은 이 설정을 끄고 모든 줄을 셉니다.
- 고시 성분은 전성분 기준이라 검토 상태와 상관없이 셉니다. 미연결 성분(`mapping_status = unconfirmed`)은 세지 않습니다.
- 한 제품 안에서 같은 태그·성분이 여러 번 나와도 한 번으로 셉니다.
- 12-13 전에 저장된 결과는 `status: "pending"`, 빈 목록 그대로 다시 보여 줍니다 (결과 저장 원칙). `rule_version`이 `0.1.0`이면 예전 기준입니다. `0.2.0`은 고시 성분 11개 기준(12-13), **`0.3.0`부터 고시 성분이 식약처 기능성 데이터의 주성분 기준**(12-14, v3.3)입니다.

#### 결과 화면에만 쓰는 값 (v3.6, 2026-12-16)

고른 루틴 분석(4-8)의 새 결과 표(화면설계서 8-8)가 쓰는 값입니다. `Analysis_Run.result_json`에 함께 저장되고 템플릿에는 전달되지만, **JSON API 응답에는 나가지 않습니다.** 판정(`result_status`)에도 쓰지 않습니다. 아래 `products[]`와 `functional_overlap`은 모두 `routine_report` 안의 값입니다.

| 값 | 설명 |
|---|---|
| `products[].ingredients` | 전성분 원문 순서 목록 `{ingredient_id, raw_ingredient_name, is_functional_ingredient}`. 표준 성분에 연결되지 않았으면 `ingredient_id`는 `null`. 전성분이 없으면 `[]` |
| `products[].functional_check_status` | 공통규칙 1.5 코드. 화면에서 "등록 없음"과 "확인 전"을 나누는 데 씀 |
| `products[].report_nos` | 기능 번호 → 식약처 보고번호·심사 품목번호 목록. 예: `{"FT02": ["2024053896"]}`. 번호가 없는 태그는 빠짐 |
| `functional_overlap.single_items` | 제품 1개에만 있는 기능성 태그 (겹침이 아님) |
| `functional_overlap.groups` | 태그마다 등록 제품(`product_ids`)과 그 태그의 공통 기능성 성분(`ingredients`). 성분과 태그의 짝은 식약처 기능성 데이터의 주성분 이름 기준 (`repository.select_ingredient_tags`) |
| `functional_overlap.ungrouped_ingredients` | 태그와 짝이 없는 공통 기능성 성분 |

- 2026-12-16 전에 저장된 결과에는 이 값들이 없습니다. 화면은 값이 없어도 열리게 만들었습니다 (화면설계서 8-8 "예외·빈 상태").
- 교체 분석(4-9)은 성분과 태그의 짝을 계산하지 않으며, 결과 화면도 이 값을 쓰지 않습니다.

#### `result_status` 판정 규칙

| 순서 | 조건 | `result_status` |
|---|---|---|
| 1 | 비교에 들어간(`included: true`) 제품이 2개 미만 | `pending` (`missing`에 `not_enough_products` 또는 `routine_empty`) |
| 2 | 분석에서 **뺀 제품**이 있음 (전성분 없음 `ingredients_missing`, 검수 안 끝남 `product_unverified`) | `partial` |
| 3 | `functional_overlap`에 겹친 태그나 고시 성분이 있음 | `overlap_found` |
| 4 | 겹친 기능성이 없음 (공통 성분은 있어도 됨) | `no_overlap` |

- 🆕 **v2.5 (결정표 J1, 12-13 팀 결정):** 판정 기준을 "공통 성분"에서 **"같은 기능성 태그·고시 성분"**으로 바꿨습니다. 정제수처럼 거의 모든 제품에 있는 성분 때문에 루틴 거의 전부가 `overlap_found`였기 때문입니다 (planning/05). 규칙 버전 `0.2.0`.
- `functional_overlap.status`는 `result_status`와 같습니다. `common_ingredients.status`는 `pending`·`partial`이면 같고, 아니면 공통 성분이 있으면 `overlap_found`, 없으면 `no_overlap`입니다.
- **성분 미연결(`mapping_unconfirmed`)은 `missing`에만 적고 `partial`로 바꾸지 않습니다** (v2.5). 화면의 "확인하지 못한 것"에는 그대로 보여 줍니다 (AC-09).
- `partial`이어도 찾은 겹침은 모두 보여줍니다. 그리고 확인하지 못한 범위(`missing`)를 따로 보여줍니다.

### 3-5. `IngredientSummary` (성분 카드용) — Should (S9)

성분 검색 결과(4-23), 성분 상세(4-24), 홈 "성분 아카이브" 카드에 씁니다 (MVP 범위 S9, H-8).

```json
{
  "ingredient_id": 7,
  "standard_name": "나이아신아마이드",
  "english_name": "Niacinamide",
  "product_count": 786,
  "is_functional_ingredient": true,
  "allergen_name": null,
  "oil_type": null
}
```

| 필드 | 뜻 | 어디서 |
|---|---|---|
| `product_count` | 이 성분이 전성분에 들어 있는 **등록 제품 수** | `product_ingredient` |
| `is_functional_ingredient` | 식약처 기능성 고시 성분인지 (비교 표 기능성 강조와 같은 목록, 3-3. v3.3부터 식약처 기능성 데이터의 주성분(`active_ingredient`)에 나온 성분, 공통규칙 2.5) | `products/service.functional_ingredient_names()` ← `functional_cosmetics_claim.active_ingredient` |
| `allergen_name` | 고시 알레르기 유발 성분이면 그 **고시 이름**, 아니면 `null`. 표준 이름이 알레르기 표의 `match_names`(다른 표기 포함)에 있으면 같다고 봄 | `allergen` (데이터 약속 3-6) |
| `oil_type` | 오일류면 `oil` / `essential_oil` / `silicone` / `solubilizer` (공통규칙 1.5), 아니면 `null` | `ingredient_oil_type` (데이터 약속 3-11) |

- **세 표시는 사실 정보입니다. 좋다·나쁘다를 뜻하지 않습니다** (공통규칙 1.4). 화면 문구도 "기능성 고시 성분", "알레르기 유발 성분(고시)", "오일/유지"처럼 이름만 씁니다. "안전·위험·주의 필요" 같은 말은 쓰지 않습니다.
- **EWG 등급은 넣지 않습니다** (판정처럼 읽힘, 공통규칙 1.4·MVP 범위 보관함 #1). **배합 목적·CAS 번호**는 seed에 없어 넣지 않습니다 (MVP 범위 S9, 12-14 M 결정).

---

## 4. JSON API 목록

| # | 메서드·주소 | 하는 일 | 폴더 | 범위 |
|---|---|---|---|---|
| 4-1 | `GET /api/products` | 제품 검색 | `products` | Must (M1) |
| 4-2 | `GET /api/products/{product_id}` | 제품 한 개의 사실 정보 (`ProductFacts`) | `products` | Must (M8의 재료) |
| 4-3 | `GET /api/vanity` | 내 화장대 (루틴 4개 + 그 외 보유 제품 + 관리 정보) | `vanity` | Must (M2, M3) |
| 4-4 | `POST /api/vanity` | 화장대에 추가 + 넣을 루틴 함께 저장 | `vanity` | Must (M2, M3) |
| 4-5 | `DELETE /api/vanity/{product_id}` | 화장대에서 한 개 삭제 (루틴에서도 빠짐) | `vanity` | Must (M2) |
| 4-20 | `POST /api/vanity/delete` | 화장대에서 여러 개 골라 삭제 | `vanity` | Must (M2) |
| 4-6 | `POST /api/routines/{routine_type}/items` | 루틴에 제품 넣기 (한 단계 여러 제품, `replace: true`면 그 단계를 이 제품으로 바꿈) | `vanity` | Must (M3) |
| 4-7 | `DELETE /api/routines/{routine_type}/items/{product_id}` | 루틴에서 제품 빼기 | `vanity` | Must (M3) |
| 4-8 | `POST /api/analysis/routine` | 루틴 분석 #1: 고른 루틴 분석 | `analysis` | Must (M4, M5) |
| 4-9 | `POST /api/analysis/replace` | 루틴 분석 #1·#2·#3: 한 단계를 새 제품으로 바꿔 분석 | `analysis` | Must (M10) |
| 4-10 | `GET /api/analysis/{analysis_id}` | 저장된 루틴 분석 결과 다시 보기 | `analysis` | Must (M4) |
| 4-11 | `POST /api/compare` | 제품 간 비교 표 만들고 기록으로 저장 (기준 포함 최대 3개) | `analysis` | Must (M8) |
| 4-18 | `GET /api/compare/{comparison_id}` | 저장된 비교 기록 다시 보기 | `analysis` | Must (M8) |
| 4-19 | `GET /api/history` | 내 기록 목록 (루틴 분석 + 제품 간 비교, 최근 50개) | `analysis` | Should |
| 4-21 | `DELETE /api/history/{kind}/{id}` | 기록 삭제 | `analysis` | Should |
| 4-12 | `GET /api/profile` | 프로필 조회 | `profile` | Must (M6) |
| 4-13 | `PUT /api/profile` | 프로필 저장·수정 | `profile` | Must (M6) |
| 4-14 | `DELETE /api/profile` | 프로필 초기화 | `profile` | Must (M6) |
| 4-15 | `GET /api/profile/options` | 프로필 선택지 목록 | `profile` | Must (M6) |
| 4-22 | `DELETE /api/me` | 내 정보 전체 지우기 (사용자와 모든 데이터) | `profile` | Must (M7) |
| 4-36 | `GET /api/me/skin-consent`<br>`PATCH /api/me/skin-consent` | 선택 피부 상태 정보 수집·이용 동의 조회 및 변경 | `profile` | Must (v2 V6) |
| 4-16 | `GET /api/products/{product_id}/functional` | 기능성(트랙 A) 원문 정보 | `functional` | Should (S1) |
| 4-17 | `GET /api/evidence/{source_id}` | 근거·출처 상세 | `evidence` | Should (S3) |
| 4-23 | `GET /api/ingredients` | 성분 검색 | `ingredients` | Should (S9) |
| 4-24 | `GET /api/ingredients/{ingredient_id}` | 성분 상세와 이 성분이 든 제품 | `ingredients` | Should (S9) |
| 4-27 | `POST /api/products/request` | 미등록 제품 등록 요청 (v4.7) | `products` | Must (PRD v6.0 AC-35) |
| 4-25 | `GET /explore` (화면) | 탐색 탭 화면 (브랜드당 최대 2개 골고루 큐레이션) | `products` | Must |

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
  "items": [ { "product_id": 101, "product_name": "...", "clean_name": "...", "brand": "...", "category": "toner", "volume": "240ml", "price": 16900, "image_url": "...", "verification_status": "verified" } ],
  "total": 1,
  "page": 1,
  "size": 20
}
```

- 🔶 (12-11 M) `q`는 띄어쓰기로 나눈 낱말이 **모두** 제품명이나 브랜드에 들어 있으면 찾습니다 (예: "라운드랩 독도"). 정렬은 브랜드 → 제품명 순. `size`가 50을 넘으면 `422 INVALID_REQUEST`.
- 결과가 없으면 `items: []`, `total: 0`. 오류가 아닙니다. 화면에는 **"찾는 제품이 아직 등록되지 않았어요."** 문구만 보여줍니다 (12-10 확정).
- 등록 요청이나 사용자가 직접 입력하는 기능은 만들지 않습니다.

### 4-2. 제품 정보 `GET /api/products/{product_id}`

이 API만 쓰는 화면은 없습니다 (PRD v5.4의 "새 제품 상세" 화면은 없어짐). 제품 간 비교 표(4-11)와 루틴 분석 #3이 **같은 service 함수**로 제품 한 개의 정보를 만들고, 이 API는 `/docs` 확인·테스트용입니다. **분석을 실행하지 않습니다.**

응답 `200`: `ProductFacts` (3-3)에 `in_vanity`(지금 사용자의 화장대에 있는지)와 `my_latest_usage_log`(로그인 시 최근 내 사용 기록, 없으면 `null`, v2 V4)를 더한 모양 (`ProductDetail`)

- 오류: 없는 제품 → `404 PRODUCT_NOT_FOUND`

### 4-3. 내 화장대 `GET /api/vanity`

화면: S-01 내 화장대

응답 `200`

```json
{
  "routines": [
    {
      "routine_type": "day",
      "title": "아침 루틴",
      "steps": [
        { "category": "cleanser", "products": [ { "...ProductSummary...": "" } ], "product": { "...첫 제품...": "" }, "count": 1 },
        { "category": "toner", "products": [ { "...토너 A...": "" }, { "...토너 B...": "" } ], "product": { "...토너 A...": "" }, "count": 2 },
        { "category": "ampoule", "products": [], "product": null, "count": 0 },
        { "category": "lotion/cream", "products": [ { "...ProductSummary...": "" } ], "product": { "...": "" }, "count": 1 },
        { "category": "suncare", "products": [], "product": null, "count": 0 }
      ],
      "count": 4
    },
    { "routine_type": "night", "title": "저녁 루틴", "steps": [ "...같은 모양..." ], "count": 2 },
    { "routine_type": "sub1", "title": "추가 루틴 1", "steps": [ "...같은 모양..." ], "count": 0 },
    { "routine_type": "sub2", "title": "추가 루틴 2", "steps": [ "...같은 모양..." ], "count": 0 }
  ],
  "other_products": [
    {
      "category": "toner",
      "items": [ { "product": { "...ProductSummary...": "" }, "added_at": "2026-12-10T14:30:00+09:00" } ]
    }
  ],
  "owned_items": [ { "...VanityItemDetail (아래)...": "" } ],
  "vanity_count": 6
}
```

| 필드 | 설명 |
|---|---|
| `routines` | 🆕 v4.7 항상 4개 (`day` 아침, `night` 저녁, `sub1` 추가 1, `sub2` 추가 2 순서, PRD v6.0). 각 루틴의 `steps`는 항상 5개, 루틴 단계 순서. **한 단계에 제품 여러 개**: `products`(넣은 순서), `count`. `product`는 첫 제품(옛 화면 호환), 빈 단계는 `products: []`·`product: null`. 옛 값 `main`은 서버가 `day`로 읽음 |
| `other_products` | **어느 루틴에도 넣지 않은** 화장대 제품. 카테고리별로 묶음 (루틴 단계 순서, 그 밖의 카테고리는 맨 뒤). 묶음 안은 최근 추가 순. 제품이 없는 카테고리는 빼고 보냄 |
| `owned_items` | 🆕 v4.7 활성 보유 제품 전체와 관리 정보 (`VanityItemDetail`: `product`, `added_at`, `opened_at` 개봉일, `expiration_date` 유통기한, `rating` 1~5, `user_notes` 메모, `season` 계절, `is_stored` 보관 여부, `is_finished` 완료 여부, `finished_at` 완료일시, `routine_types`·`routine_labels`, `d_day`·`d_day_label` 유통기한까지 남은 날, `status_code`/`status_label` `stored` 보관중, `finished` 다 썼어요 등). **분석에는 쓰지 않고 알림도 없음** (PRD v6.0 AC-34, v2 V2) |
| `finished_items` | 🆕 v5.0 다 쓴 제품 목록 (`is_finished=true`). 활성 루틴에서는 빠지며 `product_usage_log` 기록은 보존됨 (v2 V2) |
| `vanity_count` | 활성 화장대 제품 수 (`is_finished=false` 기준, 같은 제품이 여러 루틴에 있어도 1개로 셈) |
| `finished_count` | 🆕 v5.0 다 쓴 제품 수 |

- 화장대가 비어 있으면 `routines`의 모든 단계가 `null`, `other_products: []`, `vanity_count: 0`. 화면은 첫 제품 등록을 안내합니다 (공통규칙 4.3).

### 4-4. 화장대에 추가 `POST /api/vanity`

화면: S-01-1에서 바로 추가 후 화장대에서 루틴 관리 (화면설계서 2-9). 아래 JSON API의 `routine_types`·`replace` 계약은 기존 호환을 위해 유지하되 HTML 추가는 사용하지 않습니다.

요청

```json
{ "product_id": 101, "routine_types": ["main", "sub1"], "replace": true }
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `product_id` | 예 | 추가할 제품 |
| `routine_types` | 아니오 (기본 `[]`) | 함께 넣을 루틴. `main` / `sub1` / `sub2` 중 0~3개. **비어 있으면 그 외 보유 제품**에 들어감 |
| `replace` | 아니오 (기본 `false`) | 고른 루틴의 그 단계에 이미 다른 제품이 있을 때 바꿀지. 화면은 이미 있는 제품을 미리 보여주므로 항상 `true`로 보냄 |

응답 `201`

```json
{
  "product": { "...ProductSummary...": "" },
  "added_at": "2026-12-10T14:30:00+09:00",
  "routine_types": ["main", "sub1"],
  "replaced": [ { "routine_type": "main", "category": "toner", "product_id": 87 } ]
}
```

- `replaced`: 바꿔서 루틴에서 빠진 제품. 이 제품은 **화장대에 남습니다.** 바꾼 게 없으면 `[]`.
- 단계는 제품의 `category`로 자동으로 정합니다 (AC-19).
- 화장대 추가와 루틴 넣기는 **한 번에 저장**합니다. 오류가 나면 아무것도 저장하지 않습니다.
- 오류
  - 없는 제품 → `404 PRODUCT_NOT_FOUND`
  - 이미 화장대에 있음 → `409 ALREADY_IN_VANITY` (AC-03). 루틴에 넣으려면 4-6을 씀
  - `routine_types`가 있는데 카테고리가 루틴 5단계 밖 → `422 CATEGORY_NOT_IN_ROUTINE`
  - 고른 루틴의 그 단계에 다른 제품이 있는데 `replace`가 `false` → `409 ROUTINE_STEP_OCCUPIED` (4-6과 같은 `details`)

### 4-5. 화장대에서 한 개 삭제 `DELETE /api/vanity/{product_id}`

응답 `204` (내용 없음)

- 그 제품이 들어 있던 **모든 루틴에서도 함께 빠집니다** (화면설계서 2-8).
- 화면에서는 삭제 전에 확인을 받습니다 (5장 `POST /vanity/delete`). JSON API는 확인 단계 없이 바로 지웁니다.
- 오류: 화장대에 없음 → `404 NOT_IN_VANITY`

### 4-20. 화장대에서 여러 개 골라 삭제 `POST /api/vanity/delete`

화면: S-01 "선택 삭제" (카테고리별로 체크해서 삭제, 화면설계서 2-8)

요청

```json
{ "product_ids": [87, 120] }
```

응답 `200`

```json
{
  "deleted_product_ids": [87, 120],
  "removed_from_routines": [ { "product_id": 87, "routine_types": ["main", "sub1"] } ]
}
```

- 고른 제품을 모두 지우고, 들어 있던 루틴에서도 뺍니다. `removed_from_routines`는 루틴에서 빠진 제품만 담습니다.
- **전부 지우거나 하나도 안 지웁니다.** 하나라도 화장대에 없으면 아무것도 지우지 않습니다.
- `DELETE`에는 요청 본문을 넣지 않는 것이 일반적이라 여러 개 삭제는 `POST .../delete`로 둡니다 (✅ 결정표 G3).
- 오류: `product_ids`가 비었음 → `422 INVALID_REQUEST`, 하나라도 화장대에 없음 → `404 NOT_IN_VANITY`

### 4-6. 루틴에 제품 넣기 `POST /api/routines/{routine_type}/items`

화면: S-01 내 화장대, 화장대 제품 관리 화면의 아침·저녁 선택 (화면설계서 2-1·2-7)

주소의 `routine_type`: `day` / `night` / `sub1` / `sub2` (공통규칙 1.5, v4.7). 옛 값 `main`·`morning`은 `day`로 읽음. 다른 값이면 `422 INVALID_REQUEST`

요청

```json
{ "product_id": 101, "replace": false }
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `product_id` | 예 | 넣을 제품 (화장대에 있어야 함) |
| `replace` | 아니오 (기본 `false`) | 🆕 v4.7 `false`: 그 단계에 **함께 추가** (한 단계 여러 제품). `true`: 그 단계의 기존 제품을 모두 빼고 이 제품만 넣음. 빠진 제품은 화장대에 남음 |

응답 `201`: 그 루틴 한 개 (4-3의 `routines` 한 개와 같은 모양) + `"replaced_product_id": null` (v4.7부터 항상 `null`)

**⏸ 아래는 v4.6까지의 "한 단계 1개" 동작이에요. v4.7(PRD v6.0)부터 서버는 409를 보내지 않고 함께 추가해요. 기록용으로 남겨요.**

**자리에 이미 제품이 있을 때 (✅ 12-10, ⓑ 바꿀지 물어보기)**

1. `replace: false`로 보냄 → 그 단계에 다른 제품이 있으면 아무것도 바꾸지 않고 `409 ROUTINE_STEP_OCCUPIED`:

```json
{
  "error": {
    "code": "ROUTINE_STEP_OCCUPIED",
    "message": "메인 루틴 토너 자리에 '토너 X'가 있어요. '토너 Y'로 바꿀까요?",
    "details": {
      "routine_type": "main",
      "category": "toner",
      "current_product": { "...ProductSummary (토너 X)...": "" },
      "new_product": { "...ProductSummary (토너 Y)...": "" }
    }
  }
}
```

2. 화면이 "[바꾸기] [취소]"를 보여줌
3. [바꾸기] → 같은 요청을 `replace: true`로 다시 보냄 → Y가 들어가고 X는 **화장대에 남음** (다른 루틴에도 없으면 그 외 보유 제품으로)
4. [취소] → 아무것도 보내지 않음

- **단계는 제품의 `category`로 자동으로 정합니다.** 사용자가 단계를 고르지 않습니다 (AC-19).
- 같은 제품을 다른 루틴에도 넣을 수 있습니다.
- 오류
  - 화장대에 없는 제품 → `404 NOT_IN_VANITY` (화장대에 먼저 추가)
  - 카테고리가 루틴 5단계에 없음 → `422 CATEGORY_NOT_IN_ROUTINE`
  - ~~그 단계에 다른 제품이 있고 `replace`가 `false` → `409 ROUTINE_STEP_OCCUPIED`~~ (v4.7부터 없음, 함께 추가)
  - 같은 제품이 이미 그 루틴에 있음 → 오류 없이 그대로 `201`

### 4-7. 루틴에서 제품 빼기 `DELETE /api/routines/{routine_type}/items/{product_id}`

응답 `204`

- **고른 루틴에서만** 빠지고 다른 루틴과 **화장대에는 남습니다.** 어느 루틴에도 없으면 그 외 보유 제품에 보입니다 (화면설계서 2-8).
- 오류: 그 루틴에 없음 → `404 NOT_IN_ROUTINE`

### 4-8. 루틴 분석 #1: 고른 루틴 분석 `POST /api/analysis/routine`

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
    "columns": [ { "...ProductFacts (A)...": "" }, { "...ProductFacts (B)...": "" } ],
    "shared_ingredient_ids": [1, 7]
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
| `pair_comparison` | **#3** A와 B **두 제품만** 나란히 놓은 비교 (4-11의 비교 표와 같은 모양, A가 기준). 루틴의 다른 제품은 들어가지 않음. `routine`이면 `null`. 🆕 v2.3 `shared_ingredient_ids`(A·B 둘 다에 있는 표준 성분 번호)도 4-11과 같이 넣어 🟡 색칠을 똑같이 함 — 루틴 분석 #3과 제품 간 비교는 보여 주는 항목이 같음 (공통규칙 4.3 이름 규칙). 계산은 `analysis/service.shared_ingredient_ids()` 하나를 같이 씀 |
| `summary` | 🆕 v3.8 **3줄 요약 문장**. `routine`일 때는 `overlap`·`features`·`unverified`, `replace`일 때는 `added`·`removed`·`overlap_change`·`unverified` 문장 제공 (표 상단 요약 카드용) |
| `data_version`, `rule_version` | `backend/config.py`의 값 (AC-10) |

- 분석할 때마다 `Analysis_Run`에 한 줄 저장하고, **결과 전체를 `result_json`에 함께 저장**합니다 (공통규칙 3.4). `Analysis_Run.result_status`에는 `routine`이면 #1의, `replace`면 #2의 `result_status`를 넣습니다. 다시 볼 때는 다시 계산하지 않고 저장된 것을 그대로 돌려줍니다 (4-10).
- 루틴이 비어 있으면 오류가 아니라 `routine_report.result_status: "pending"` + `routine_empty`입니다. 다만 화면에서는 빈 루틴의 `분석하기`를 막습니다 (6장).

### 4-9. 루틴 분석 #1·#2·#3: 바꿔서 분석 `POST /api/analysis/replace` — Must (M10, 12-13 S2에서 옮김)

> 🆕 **v2.6: 서버 만듦 (12-13).** #2는 #1과 같은 판정(3-4, 결정표 J1)이고, #3은 4-11과 같은 계산(`shared_ingredient_ids` 포함)을 씁니다. 화면(S-02-1 `replace.html`, 결과의 #2·#3)은 H.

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
- #2(`replaced_report`)의 제품 순서는 #1과 같고, A 자리에 B가 들어갑니다. 기능성 태그는 #1과 같은 기준(검토 끝난 줄만, 발표판 스위치)으로 셉니다.
- 저장: `Analysis_Run`에 `analysis_type = replace`, `replaced_product_id`(A)·`new_product_id`(B), `result_status`는 #2의 상태. 내 기록 제목은 "메인 루틴 분석 (A 이름 → B 이름)".

### 4-10. 저장된 루틴 분석 결과 `GET /api/analysis/{analysis_id}`

화면: 결과 주소(`/analysis/{analysis_id}`)에서 씀. 4-8·4-9로 분석한 결과를 **다시 계산하지 않고** 저장된 그대로 돌려줍니다.

응답 `200`: `IntegratedResult` (저장할 때의 `data_version`, `rule_version` 그대로)

- 지금 요청한 사람(`get_current_user_id()`)과 분석한 사람(`Analysis_Run.user_id`)이 다르면 `404 ANALYSIS_NOT_FOUND`. 남의 결과가 "있다"는 것도 알려주지 않기 위해 403이 아니라 404로 보냅니다.
- 비회원 쿠키를 지우면 예전 결과를 다시 볼 수 없습니다 (사용자가 바뀐 것으로 봄).

### 4-11. 제품 간 비교 표 만들기 `POST /api/compare`

화면: S-03에서 `비교하기` → S-03-1 (화면설계서 2-10)

요청

```json
{ "base_product_id": 101, "product_ids": [205, 330] }
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `base_product_id` | 예 | 사용자가 지정한 기준 제품 A |
| `product_ids` | 예 | 비교할 제품. **기준 포함 최대 3개**이므로 1~2개 |

응답 `201`: `ComparisonResult`

```json
{
  "comparison_id": 42,
  "created_at": "2026-12-10T14:30:00+09:00",
  "base_product_id": 101,
  "columns": [
    { "...ProductFacts (기준 A)...": "" },
    { "...ProductFacts (B)...": "" },
    { "...ProductFacts (C)...": "" }
  ],
  "shared_ingredient_ids": [1, 7, 112],
  "summary": {
    "same": "두 제품 모두 미백 기능성 성분이 들어있어요.",
    "different": "A 제품에만 진정 케어 성분이 포함되어 있어요.",
    "unverified": "식약처 고시 외 성분은 연구 요약 정보를 참고해 주세요."
  },
  "data_version": "2026-12-10.1",
  "rule_version": "0.1.0"
}
```

- `columns`는 **기준 제품이 맨 앞**, 그다음은 요청한 순서입니다.
- 🆕 v3.8 `summary`: 비교 결과 화면 상단에 노출하는 **3줄 핵심 요약 문장** (`same`: 같은 점, `different`: 다른 점, `unverified`: 미검증/주의 안내). 기존 상세 비교 표(`columns`)는 그대로 유지하면서 사용자 이해도를 높임.
- 🆕 v2.0 `shared_ingredient_ids`: 비교한 제품 중 **2개 이상에 들어 있는 표준 성분 번호**(`ingredient_id`) 목록, 작은 번호 순. 미연결 성분은 넣지 않습니다. 전성분의 다른 제품 포함 배경 강조에 씁니다 (3-3 화면 문구). "겹친다"는 판정이 아니라 사실 표시이고, 배지나 결과 상태는 두지 않습니다. 저장된 기록(4-18)에도 그대로 들어 있습니다.
- **만들 때 기록으로 저장합니다** (✅ 12-10, 이전에는 저장하지 않았음). 결과 전체를 `Comparison_Run.result_json`에 저장하고, 4-18로 그대로 다시 봅니다.
- **어느 제품이 낫다는 판정이나 추천을 넣지 않습니다** (공통규칙 1.4). 제품별 사실만 나란히 보여줍니다.
- 오류
  - 없는 제품 → `404 PRODUCT_NOT_FOUND`
  - `product_ids`가 없거나 3개 이상, 기준 제품이 `product_ids`에 또 들어 있음 → `422 INVALID_REQUEST`

### 4-18. 저장된 비교 기록 `GET /api/compare/{comparison_id}`

화면: 비교 결과 주소(`/compare/{comparison_id}`)에서 씀.

응답 `200`: `ComparisonResult` (저장할 때 그대로. **다시 만들지 않음**)

- 데이터가 그 뒤에 바뀌어도 저장할 때의 내용이 보입니다. 화면 아래에 `data_version`을 표시합니다.
- 다른 사람의 기록이거나 없는 기록 → `404 COMPARISON_NOT_FOUND` (4-10과 같은 이유로 403이 아니라 404)

### 4-19. 내 기록 목록 `GET /api/history` — Should

화면: S-04 내 기록

응답 `200`

```json
{
  "items": [
    {
      "kind": "comparison",
      "id": 42,
      "created_at": "2026-12-10T14:30:00+09:00",
      "title": "제품 간 비교",
      "product_names": ["토너 X", "토너 Y", "토너 Z"],
      "url": "/compare/42"
    },
    {
      "kind": "analysis",
      "id": 15,
      "created_at": "2026-12-10T13:05:00+09:00",
      "title": "메인 루틴 분석 (토너 X → 토너 Y)",
      "product_names": ["클렌저 P", "토너 X", "앰플 R"],
      "url": "/analysis/15"
    }
  ]
}
```

- 루틴 분석(`Analysis_Run`)과 제품 간 비교(`Comparison_Run`)를 **한 목록에 최근 순**으로 보냅니다. **최근 50개까지** 보냅니다 (✅ 12-10). 51번째부터는 목록에 나오지 않지만 지우지는 않습니다.
- `kind`: `analysis` / `comparison`. `title`은 화면에 그대로 쓰는 문구입니다.
- 본인 기록만 보냅니다. 기록이 없으면 `items: []`.
- 기록 지우기는 4-21입니다.

### 4-21. 기록 삭제 `DELETE /api/history/{kind}/{id}` — Should

화면: S-04 내 기록의 줄마다 "삭제" (✅ 12-10, 결정표 G2)

주소의 `kind`: `analysis` / `comparison`, `id`: `analysis_id` 또는 `comparison_id`

응답 `204`

- 그 기록(`Analysis_Run` 또는 `Comparison_Run` 한 줄)을 지웁니다. 지운 뒤에는 결과 주소(`/analysis/{id}`, `/compare/{id}`)를 열어도 "찾을 수 없어요"가 나옵니다.
- 화장대·루틴·제품에는 영향이 없습니다.
- 오류: 없거나 다른 사람의 기록 → `404 ANALYSIS_NOT_FOUND` / `404 COMPARISON_NOT_FOUND`, `kind`가 틀림 → `422 INVALID_REQUEST`

### 4-12. 프로필 조회 `GET /api/profile`

> **권한**: **회원 전용 (`user_type == 'member'`)** (12-12 PM 승인). 비회원이 호출하면 `403 MEMBER_ONLY` 오류를 반환합니다.

응답 `200`. 입력한 적이 없으면 모든 값이 `null` / `[]`. 오류가 아닙니다 (AC-01).

```json
{
  "nickname": "민트",
  "skin_type": "combination",
  "sensitivity": "sensitive",
  "skin_concerns_agreed": true,
  "skin_concerns": ["pore", "acne", "other"],
  "skin_concerns_other": "홍조",
  "updated_at": "2026-12-10T14:00:00+09:00"
}
```

### 4-13. 프로필 저장·수정 `PUT /api/profile`

> **권한**: **회원 전용 (`user_type == 'member'`)** (12-12 PM 승인). 비회원이 호출하면 `403 MEMBER_ONLY` 오류를 반환합니다.

요청: 4-12와 같은 모양에서 `updated_at` 제외.

응답 `200`: 저장된 프로필 (4-12 모양)

| 필드 | 필수 | 규칙 |
|---|---|---|
| `skin_type` | **예** | 공통규칙 1.5 값. 없으면 `422 INVALID_REQUEST` |
| `sensitivity` | **예** | 공통규칙 1.5 값 (`sensitive`, `normal`, `unknown`). 없으면 `422 INVALID_REQUEST` |
| `nickname` | 아니오 | 앞뒤 공백을 지우고 최대 20자. 비면 `null`. 넘으면 `422 INVALID_REQUEST` |
| `skin_concerns_agreed` | 아니오 | 피부 고민 저장 동의 (`true`/`false`, 기본 `false`). **`false`면 피부 고민을 저장하지 않고, 이미 저장된 피부 고민·직접 입력도 지움.** 동의 시각은 `User_Profile.skin_concerns_agreed_at`에 저장 (화면설계서 2-6-1) |
| `skin_concerns` | 아니오 | 공통규칙 1.5 코드 목록 (8개 + `other`). 여러 개, 안 골라도 됨(`[]`). 목록에 없는 코드는 `422 INVALID_REQUEST`. **`skin_concerns_agreed`가 `false`인데 하나라도 고르면 `422 INVALID_REQUEST`** ("피부 고민을 저장하려면 동의에 체크해 주세요") |
| `skin_concerns_other` | 아니오 | "기타" 직접 입력. `skin_concerns`에 `other`가 있을 때만 저장, 없으면 무시하고 `null`. `other`인데 비어 있으면 `null` (오류 아님). 앞뒤 공백을 지우고 최대 50자 |

- 프로필 **전체를 건너뛰는 것**은 이 API를 부르지 않는 것입니다 (AC-01). 저장할 때만 필수 항목을 검사합니다.
- 닉네임과 직접 입력 내용은 화면에 그대로 보여주되 HTML로 해석하지 않습니다 (Jinja2 기본 자동 이스케이프 유지).
- 프로필은 분석 결과에 영향을 주지 않습니다 (AC-13). 분석 API는 프로필을 읽지 않습니다.

### 4-14. 프로필 초기화 `DELETE /api/profile`

> **권한**: **회원 전용 (`user_type == 'member'`)** (12-12 PM 승인). 비회원이 호출하면 `403 MEMBER_ONLY` 오류를 반환합니다.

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

### 4-22. 내 정보 전체 지우기 `DELETE /api/me`

응답 `204`. 지금 사용자(`User`)와 그 사용자의 **모든 데이터**(프로필, 화장대, 루틴, 루틴 분석 기록, 비교 기록)를 지우고, 비회원 쿠키(회원이면 로그인 쿠키)도 지웁니다. 되돌릴 수 없습니다.

- 비회원에게는 이것이 "탈퇴"입니다. 다시 쓰려면 시작 화면에서 새로 동의합니다.
- 한 번에 처리합니다. 일부만 지워지면 안 됩니다 (결정표 G3와 같은 방식).
- 지운 뒤 같은 쿠키로 요청하면 사용자가 없으므로 `401 NO_USER`.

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

### 4-23. 성분 검색 `GET /api/ingredients` — Should (S9)

화면: 성분 검색 `/ingredients` (홈 "성분 아카이브" 카드에서 들어감, H-8)

| 요청 값 (주소 뒤 `?`) | 필수 | 설명 |
|---|---|---|
| `q` | 아니오 | 검색어. 성분 한글 이름·영문 이름·다른 표기(`aliases`)에 포함되면 찾음. 흔히 부르는 이름(예: 히알루론산)은 성분 사전 이름(하이알루로…)으로도 찾음 (아래 "흔한 이름") |
| `page` | 아니오 | 페이지 번호, 기본 `1` |
| `size` | 아니오 | 한 페이지 개수, 기본 `20`, 최대 `50` |

응답 `200`

```json
{
  "items": [ { "ingredient_id": 7, "standard_name": "나이아신아마이드", "english_name": "Niacinamide", "product_count": 786, "is_functional_ingredient": true, "allergen_name": null, "oil_type": null } ],
  "total": 1,
  "page": 1,
  "size": 20
}
```

- `q`는 띄어쓰기로 나눈 낱말이 **모두** 한 성분의 이름들 중 하나에 들어 있으면 찾습니다 (4-1과 같은 방식). 정렬은 **많은 제품에 든 성분부터**, 같으면 이름순.
- 결과가 없으면 `items: []`, `total: 0`. 오류가 아닙니다. 화면 문구 예: "찾는 성분이 아직 등록되지 않았어요."
- 🆕 v3.2 **흔한 이름 짝 목록**: 성분 사전은 KCIA 표준 이름이라 "히알루론산"·"구연산"이 아니라 "하이알루로닉애씨드"·"시트릭애씨드"로 적혀 있어요. 그래서 짝 목록 파일 `backend/features/ingredients/common_names.csv`를 두고, 검색어 낱말이 어떤 줄의 흔한_이름과 **똑같으면** 그 줄의 표준 이름으로도 함께 찾습니다 (원래 낱말도 그대로 찾음, 영문은 대소문자 무시).
  - 파일 모양: **성분 2,751개마다 한 줄** — `성분_번호, 표준_이름, 영문_이름, 이미_있는_다른_표기, 제품_수, 흔한_이름(| 구분, 없으면 빈칸), 자동_검증(흔한 이름마다 확인 방법: 웹 근거·영문 이름 일치·영문 이름 대조), 확인(✅·❌, 사람)`. 흔한 이름이 있는 성분 260개, 흔한 이름 134개. `확인`이 ❌인 줄은 검색에 쓰지 않아요.
  - 흔한 이름은 그 성분 자체 줄에만 적어요 (예: 글리세롤은 글리세린 줄에만). 표준 이름을 친 것과 같아서 이름에 그 말이 든 성분(에틸헥실글리세린 등)도 함께 찾아져요.
  - 예: 히알루론산 → 하이알루로, 구연산 → 시트릭애씨드, 비타민B12 → 사이아노코발아민, 시카 → 병풀, 카렌듈라 → 포트마리골드, 콩기름 → 돌콩오일, 유산균 → 락토바실러스·비피다
  - 전성분 2,751개를 보고 AI가 후보를 만들고 자동 검사함. **M 확인 전** (`확인` 칸). Step 2에서 J 데이터(`ingredients.csv` 일반명 칸)로 옮길 예정
  - 검색에만 쓰고 전성분 연결(매핑)에는 쓰지 않아요. AHA·BHA·PHA·실리콘·PEG처럼 성분 종류를 묶어 부르는 말은 넣지 않았어요.
  - 띄어 쓴 검색어가 붙이면 흔한_이름이 되면 한 낱말로 봐요. 예: "비타민 C" → "비타민C"
- 🆕 v3.2 **띄어쓰기·붙임표 무시**: 한글 이름·다른 표기는 띄어쓰기와 `-`를 빼고도 비교해요. 예: "베타글루칸" → 베타-글루칸, "클로렐라불가리스" → 클로렐라 불가리스추출물
- 🆕 v3.2 **자동 바꿈 규칙**: 짝 목록에 없어도 흔한 표기 차이는 KCIA 표준 표기로 바꿔 함께 찾습니다 (`SPELLING_RULES`·`ACID_ENDINGS`, `backend/features/ingredients/service.py`).
  1. 표기 바꿈 18가지: 히알루 → 하이알루, 트리 → 트라이, 디 → 다이, 글리콜 → 글라이콜, 부틸 → 뷰틸, 에칠 → 에틸, 메칠 → 메틸, 메치콘 → 메티콘, 이소 → 아이소, 니아신 → 나이아신, 시아노 → 사이아노, 펩티드 → 펩타이드, 가수분해 → 하이드롤라이즈드, 수소첨가 → 하이드로제네이티드, 로스·코스·토스·노스 → 로오스·코오스·토오스·노오스. 예: 부틸렌글리콜 → 부틸렌글라이콜, 가수분해콜라겐 → 하이드롤라이즈드콜라겐, 글루코스 → 글루코오스
  2. "○○산"(3글자 이상) → "○○익애씨드"·"○○릭애씨드"·"○○애씨드". 줄기 끝이 바뀌는 6가지: 르브 → 빅(아스코르브산 → 아스코빅애씨드), 르 → 릭(스테아르산), 론 → 로닉(히알루론산), 트 → 틱(락트산·팔미트산), 빈 → 빅(소르빈산), 삼 → 사믹(트라넥삼산)
  3. "○○유"(3글자 이상) → "○○오일"·"○○씨오일". 예: 올리브유 → 올리브오일, 해바라기유 → 해바라기씨오일. "○○오일 → ○○씨오일"은 넣지 않음 (녹차오일=잎 오일, 녹차씨오일=씨 오일처럼 다른 성분이 섞임). 씨 오일 하나뿐인 것(호호바·해바라기·마카다미아)은 짝 목록에
  - 규칙은 결과를 넓히기만 하고 원래 찾아지던 것은 그대로예요. 표준 이름 2,751개를 그대로 검색했을 때 결과가 늘어난 것은 0개 (12-14 확인).

### 4-24. 성분 상세 `GET /api/ingredients/{ingredient_id}` — Should (S9)

화면: 성분 상세 `/ingredients/{ingredient_id}`

| 요청 값 (주소 뒤 `?`) | 필수 | 설명 |
|---|---|---|
| `page`, `size` | 아니오 | 이 성분이 든 **제품 목록**의 페이지 (기본 `1`, `20`, 최대 `50`) |

응답 `200`

```json
{
  "ingredient": { "ingredient_id": 98, "standard_name": "마카다미아씨오일", "english_name": "Macadamia Ternifolia Seed Oil", "product_count": 100, "is_functional_ingredient": false, "allergen_name": null, "oil_type": "oil" },
  "aliases": [],
  "kcia_definition": "이 원료는 마카다미아 Macadamia ternifolia의 씨에서 얻은 고정유(불휘발성 오일)이다.",
  "products": [ { "product_id": 1194, "product_name": "...", "clean_name": "...", "brand": "AHC", "category": "ampoule", "volume": "40ml", "image_url": "...", "verification_status": "verified" } ],
  "page": 1,
  "size": 20
}
```

- `ingredient`는 3-5 모양입니다. 제품 전체 수는 `ingredient.product_count`.
- `aliases`: 다른 표기 목록 (없으면 `[]`). `kcia_definition`: 오일류 성분만 KCIA 성분사전 "기원 및 정의" 원문, 아니면 `null`.
- `products`: 3-1 `ProductSummary`, 제품 검색과 같은 순서(브랜드 → 제품명). 카드를 누르면 제품 상세 `/products/{product_id}`.
- 오류: 없는 성분 → `404 INGREDIENT_NOT_FOUND`

---

### 4-27. 미등록 제품 등록 요청 `POST /api/products/request` — Must (PRD v6.0, AC-35)

화면: 검색 결과가 없을 때의 [제품 등록 요청] → 요청 폼 → 완료 화면 (화면설계서 8-6)

요청

```json
{ "brand": "브랜드", "product_name": "제품 이름", "category": "toner", "product_url": "https://...", "comment": "자주 쓰는 제품이에요" }
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `brand` | 예 | 브랜드 이름 |
| `product_name` | 예 | 제품 이름 |
| `category` | 예 | `CATEGORY_LABELS`의 5개 코드 중 하나 (공통규칙 1.5) |
| `product_url` | 아니오 | `http://` 또는 `https://`로 시작하는 주소 |
| `comment` | 아니오 | 남길 말 |

응답 `200`: `request_id`, 보낸 값 그대로, `status`(처음 값은 접수 상태), `created_at`

- 사용자 쿠키가 있어야 합니다 (`401 NO_USER`). 요청 표는 RLS를 켜 둡니다 (PRD v6.0 12.2).
- 오류: 필수 칸 빔·카테고리 틀림·주소 형식 틀림 → `422 INVALID_REQUEST` (메시지에 고칠 칸 안내)
- 요청을 받아도 제품이 바로 생기지 않아요. 데이터 담당이 확인해 추가합니다. 처리 결과 알림은 없어요.

### 4-25. 이브(EVE) 챗봇 질문 `POST /api/eve/chat` — Must (12-19 확정)

같은 처리: `POST /api/chat` (별칭, `/docs`에는 안 보임). 원본 계약: [이브 챗봇 명세서](planning/10_eve-chatbot-spec.md) §5.2.2. 화면: 모든 화면 우측 하단 이브 위젯 (`frontend/features/chatbot/eve_widget.html`, `base.html`에서 불러옴).

> **지금 상태 (2026-12-19, M):** **mock 모드만** 됩니다. 질문 문장을 보고 시연 Mock JSON(`frontend/assets/data/eve_demo_mock_v1.json`)의 Q1~Q3 답을 그대로 돌려줍니다. 도구 4개 + Gemini로 답하는 live 모드는 다음 단계에서 붙이고, 이 절을 고칩니다. 사용자 쿠키는 보지 않습니다(데모 계정 고정).

요청 본문 (JSON)

| 값 | 필수 | 설명 |
|---|---|---|
| `message` | 예 | 질문 1~500자 |
| `product_id` | 아니오 | 지금 보고 있는 제품 (시연: `1095`) |
| `capture_id` | 아니오 | 캡처 제품 ID (발표 후, 지금은 쓰지 않음) |
| `routine_ids` | 아니오 | 비교할 루틴 제품 ID, 최대 20개 (고도화, 지금은 안 씀) |
| `target_product_id` | 아니오 | v4.2 / v2 V5: 제품 되묻기(`pick_product` 또는 `pick_usage_log_product` 버튼)에서 사용자가 고른 제품. 질문 속 제품명·화면 제품보다 먼저 씀 |
| `base_product_id` | 아니오 | v4.6: 제품 화면 밖에서 비교할 때 먼저 고른 기준 제품(`actions[].type: "pick_compare_base"` 버튼). `product_id`가 없으면 이 값을 기준 제품으로 써요. 두 번째 고르기 버튼(`pick_compare`)에도 `base_product_id`가 실려 와요 |
| `compare_product_id` | 아니오 | v4.1: 비교 되묻기(`answer_class: "ask_back"`)에서 사용자가 고른 제품. `product_id`(보고 있는 제품)와 비교하고, 사용자가 있으면 비교 기록에 저장 |
| `skin_type` | 아니오 | 질문에서 말한 피부 타입 (저장하지 않음, live 모드부터) |
| `conversation_id` | 아니오 | 없으면 서버가 만들어 응답에 돌려줌 |
| `client` | 아니오 | `{ "platform": "web", "app_version": "0.1.0" }` |

```json
{ "message": "내 화장대에 나이아신아마이드 든 거 찾아줘", "product_id": 1095, "conversation_id": "c_abc123" }
```

응답 `200`

```json
{
  "request_id": "9f1c…",
  "conversation_id": "c_abc123",
  "answer": "이브가 찾아봤어요. 화장대 8개 중 6개에 나이아신아마이드가 있어요. …",
  "answer_class": "factual",
  "intent": "vanity_ingredient_search",
  "states": { "pink": "화장대 제품의 전성분을 찾아볼게요.", "purple": "화장대 8개 제품 확인 중..." },
  "facts": { "vanity_count": 8, "matched_products": 6 },
  "actions": [ { "type": "navigate", "key": "my_vanity", "label": "내 화장대에서 보기", "url": "/vanity" } ],
  "limits": [ "기준: 뷰티 아카이브 v9 (2026-12-11)" ],
  "mode": "mock",
  "model": null,
  "latency_ms": 0,
  "data_version": "v9-2026-12-11",
  "rule_version": "dre-2026.12.1"
}
```

- `answer`: 해요체 답 (줄바꿈 `\n` 포함). 공통규칙 1.4 쓰지 않는 표현 0건.
- `answer_class`: `factual`(DB 사실) · `caution`(질환·임신 등, 끝에 전문의·약사 안내) · `cannot_confirm`(확인 불가) · `ask_back`(제품 선택 되묻기) · `mixed` · `knowledge`(발표 후).
- `intent`: `vanity_ingredient_search` · `product_ingredients` · `compare_products` · `usage_log_summary`(v2 V5 내 사용 기록 요약) 등.
- `states`: 위젯 퍼플 진행 카드 문구 (없으면 `null`).
- `facts`: 사실 카드용 값 (코드가 만든 값). 모양은 질문마다 다름 — 명세서 §3. (v2 V5 `usage_log_summary`: `product`, `log_count`, `logs` 목록[평점, 재구매, 사용감태그, 기록일, 계절 포함, D7 민감 메모 제외]).
- `actions`: 이동 버튼(`type: "navigate"`, 최대 1개, `key`는 `my_vanity` · `compare` · `routine_analysis` · `product_detail` · `ingredient_dictionary`만) 또는 되묻기 선택 버튼(`type: "pick_product"` · `type: "pick_compare"` · `type: "pick_usage_log_product"`, 최대 8개).
- `mode`: `live` · `template` · `mock` · `rag`. 지금은 항상 `mock`.
- Q1~Q3에 안 맞는 질문 (mock 모드): `answer_class: "cannot_confirm"`, "지금은 추천 질문으로만 답할 수 있어요. 아래 질문 중 하나를 눌러 주세요."
- 오류: `message` 빈칸·500자 초과 → `422 INVALID_REQUEST` · 서버 환경변수 `CHATBOT_MODE=off` → `503 CHATBOT_DISABLED`

### 4-26. 이브 챗봇 상태 `GET /api/health` — Must (12-19 확정)

위젯이 `mode: 'auto'`일 때 live·mock을 고르려고 부릅니다.

응답 `200`

```json
{ "ok": true, "chatbot_mode": "mock", "data_version": "v9-2026-12-11" }
```

- `chatbot_mode`: 서버 환경변수 `CHATBOT_MODE` 값 (`live` · `mock` · `template` · `off`, 없거나 틀리면 `mock`). Stop Line 실패 시 배포 없이 `mock`으로 바꿉니다.

### 4-28. 제품 사용 기록 등록 `POST /api/products/{product_id}/usage-logs` — Must (v2 V1)

제품 상세 화면에서 사용자가 남긴 사용 기록(평점, 재구매 의사, 사용감 태그, 기록일, 계절, 메모)을 등록합니다. 동일 제품에 대해 여러 번 기록을 누적할 수 있습니다.

요청 본문

```json
{
  "rating": 5,
  "repurchase_intent": "yes",
  "feel_tags": ["촉촉함", "흡수빠름"],
  "recorded_date": "2026-12-29",
  "season": "winter",
  "memo": "건조한 겨울철에 당김 없이 촉촉함"
}
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `rating` | 선택 | 별점 정수 (1~5) |
| `repurchase_intent` | 선택 | 재구매 의사 (`"yes"` · `"maybe"` · `"no"`) |
| `feel_tags` | 선택 | 사용감 태그 목록 (문자열 배열, 기본값 `[]`) |
| `recorded_date` | 선택 | 기록 기준일 (`YYYY-MM-DD`, 생략 시 오늘 날짜) |
| `season` | 선택 | 계절 (`"spring"` · `"summer"` · `"fall"` · `"winter"`, 생략 시 `recorded_date` 월 기준으로 자동 판정) |
| `memo` | 선택 | 자유 메모 (문자열) |

- **계절 자동 판정 규칙**: 3~5월 `spring`, 6~8월 `summer`, 9~11월 `fall`, 12~2월 `winter`
- 응답 `201 Created`: 생성된 사용 기록 객체 (`4-29`의 항목과 동일)
- 오류: 제품 없음 → `404 PRODUCT_NOT_FOUND` · 비회원/회원 쿠키 없음 → `401 NO_USER` · 유효하지 않은 평점(1~5 밖) 또는 재구매 의사 값 → `422 INVALID_REQUEST`

### 4-29. 제품 사용 기록 목록 조회 `GET /api/products/{product_id}/usage-logs` — Must (v2 V1)

현재 로그인한 사용자(비회원/회원)가 해당 제품에 남긴 사용 기록 목록을 최신 기록일(`recorded_date` DESC, `log_id` DESC) 순으로 조회합니다. 미인증 사용자의 경우 빈 목록(`items: []`, `total: 0`)을 반환합니다.

응답 `200`

```json
{
  "items": [
    {
      "log_id": 1,
      "user_id": 10,
      "product_id": 101,
      "rating": 5,
      "repurchase_intent": "yes",
      "feel_tags": ["촉촉함", "흡수빠름"],
      "recorded_date": "2026-12-29",
      "season": "winter",
      "memo": "건조한 겨울철에 당김 없이 촉촉함",
      "created_at": "2026-12-29T11:00:00+09:00",
      "updated_at": "2026-12-29T11:00:00+09:00"
    }
  ],
  "total": 1
}
```

- 오류: 제품 없음 → `404 PRODUCT_NOT_FOUND`

### 4-30. 제품 사용 기록 삭제 `DELETE /api/products/{product_id}/usage-logs/{log_id}` — Must (v2 V1)

자신이 남긴 제품 사용 기록을 삭제합니다.

응답 `200`

```json
{
  "ok": true
}
```

- 오류: 사용 기록 없음 또는 타인의 기록 → `404 USAGE_LOG_NOT_FOUND` · 비회원/회원 쿠키 없음 → `401 NO_USER`

### 4-31. 화장대 제품 "다 썼어요" 전환 `POST /api/vanity/products/{product_id}/finish` (또는 `PATCH`) — Must (v2 V2)

> **단축 경로 호환**: `POST/PATCH /api/vanity/{product_id}/finish` 도 동일하게 지원합니다.

화장대에 보유 중인 제품을 "다 썼어요" 상태로 전환합니다. 전환 시 활성 루틴(`user_routine_item`)에서는 자동으로 제외되지만, 해당 제품에 남겨둔 사용 기록(`product_usage_log`)은 온전히 보존됩니다.

응답 `200`

```json
{
  "ok": true,
  "product_id": 101,
  "status_code": "finished",
  "status_label": "다 썼어요",
  "is_finished": true,
  "finished_at": "2026-12-29T14:40:00+09:00"
}
```

- 오류: 내 화장대에 없는 제품 → `404 NOT_IN_VANITY` · 비회원/회원 쿠키 없음 → `401 NO_USER`

### 4-32. 화장대 제품 "다 썼어요" 복원 `POST /api/vanity/products/{product_id}/restore` (또는 `PATCH`) — Must (v2 V2)

> **단축 경로 호환**: `POST/PATCH /api/vanity/{product_id}/restore` 도 동일하게 지원합니다.

"다 썼어요" 상태의 제품을 다시 사용 중(활성 화장대)으로 복원합니다. 복원 시 `is_finished=false`, `finished_at=null`로 초기화됩니다.

응답 `200`

```json
{
  "ok": true,
  "product_id": 101,
  "status_code": "unassigned",
  "status_label": "미지정",
  "is_finished": false,
  "finished_at": null
}
```

- 오류: 내 화장대에 없는 제품 → `404 NOT_IN_VANITY` · 비회원/회원 쿠키 없음 → `401 NO_USER`

### 4-33. 제품 사용 기록 수정 `PUT /api/products/{product_id}/usage-logs/{log_id}` (또는 `PATCH`) — Must (v2 V3)

자신이 남긴 제품 사용 기록의 내용(별점, 다시 살 생각, 사용감 태그, 기록 날짜, 계절, 메모)을 수정합니다.

요청 본문: `ProductUsageLogIn` (4-28과 동일)

```json
{
  "rating": 4,
  "repurchase_intent": "yes",
  "feel_tags": ["촉촉해요", "산뜻해요"],
  "recorded_date": "2026-11-20",
  "season": "autumn",
  "memo": "계속 써보니 속건조가 잡히고 좋아요."
}
```

응답 `200`: `ProductUsageLogOut`

```json
{
  "log_id": 12,
  "user_id": 1,
  "product_id": 101,
  "rating": 4,
  "repurchase_intent": "yes",
  "feel_tags": ["촉촉해요", "산뜻해요"],
  "recorded_date": "2026-11-20",
  "season": "autumn",
  "memo": "계속 써보니 속건조가 잡히고 좋아요.",
  "created_at": "2026-12-29T11:00:00+09:00",
  "updated_at": "2026-12-29T15:00:00+09:00"
}
```

- 오류: 사용 기록 없음 또는 타인의 기록 → `404 USAGE_LOG_NOT_FOUND` · 제품 없음 → `404 PRODUCT_NOT_FOUND` · 유효하지 않은 값(별점 1~5 밖, repurchase_intent/season 오류 등) → `422 INVALID_REQUEST` · 비회원/회원 쿠키 없음 → `401 NO_USER`

### 4-34. 뷰티 다이어리(아카이브) API 및 제품 사용 기록 연계 — Must (v2 V6)

뷰티 다이어리(아카이브) 기록을 작성·조회·수정·삭제하고, 다이어리에 선택된 제품(`selected_products`)의 최근 사용 기록 및 해당 날짜에 작성된 제품별 사용 평가(`day_usage_logs`)를 함께 연계하여 반환합니다.

#### 주요 엔드포인트
- `GET /api/diary/today`: 오늘의 다이어리 기록 조회 (기록 없으면 `null`)
- `POST /api/diary`: 다이어리 기록 저장 (당일 기록이 이미 있으면 갱신, 없으면 생성)
- `GET /api/diary/history?month=YYYY-MM&limit=50&offset=0`: 다이어리 과거 기록 목록 및 총 건수
- `GET /api/diary/date/{date_str}`: 특정 날짜(`YYYY-MM-DD`) 기록 조회 (기록 없으면 `null`)
- `GET /api/diary/{note_id}`: 다이어리 기록 상세 조회
- `PUT /api/diary/{note_id}`: 다이어리 기록 수정
- `DELETE /api/diary/{note_id}`: 다이어리 기록 삭제 (`204 No Content`)

#### 요청 본문: `DiaryRecordIn`
```json
{
  "record_date": "2026-12-29",
  "skin_conditions": ["dry", "sensitive"],
  "morning_routine_completed": true,
  "evening_routine_completed": true,
  "selected_product_ids": [101, 102],
  "memo": "오늘 저녁 루틴 후 당김 없이 촉촉함 유지됨."
}
```

#### 응답 본문: `DiaryRecordOut`
```json
{
  "id": 1,
  "user_id": 1,
  "record_date": "2026-12-29",
  "skin_conditions": ["dry", "sensitive"],
  "morning_routine_completed": true,
  "evening_routine_completed": true,
  "selected_product_ids": [101, 102],
  "selected_products": [
    {
      "product_id": 101,
      "product_name": "수분 진정 크림",
      "brand": "라운드랩",
      "category": "cream",
      "clean_name": "수분 진정 크림",
      "image_url": "/static/images/products/101.jpg",
      "my_latest_usage_log": {
        "log_id": 15,
        "rating": 5,
        "repurchase_intent": "yes",
        "feel_tags": ["촉촉해요", "순해요"],
        "recorded_date": "2026-12-29",
        "season": "winter",
        "memo": "트러블 없이 너무 편안해요."
      }
    }
  ],
  "day_usage_logs": [
    {
      "log_id": 15,
      "product_id": 101,
      "product_name": "수분 진정 크림",
      "brand": "라운드랩",
      "clean_name": "수분 진정 크림",
      "image_url": "/static/images/products/101.jpg",
      "rating": 5,
      "repurchase_intent": "yes",
      "feel_tags": ["촉촉해요", "순해요"],
      "recorded_date": "2026-12-29",
      "season": "winter",
      "memo": "트러블 없이 너무 편안해요.",
      "created_at": "2026-12-29T21:00:00+09:00"
    }
  ],
  "memo": "오늘 저녁 루틴 후 당김 없이 촉촉함 유지됨.",
  "created_at": "2026-12-29T21:00:00+09:00",
  "updated_at": "2026-12-29T21:00:00+09:00"
}
```

| 필드 | 설명 |
|---|---|
| `selected_products[].my_latest_usage_log` | 🆕 v5.3 (v2 V6). 해당 다이어리에서 선택한 제품(`selected_product_ids`)의 로그인 사용자 기준 가장 최근 사용 평가 기록. 미작성 시 `null` |
| `day_usage_logs` | 🆕 v5.3 (v2 V6). 해당 다이어리 작성 일자(`record_date`)에 사용자가 남긴 제품 사용 평가(`product_usage_log`) 목록. 다이어리와 제품별 사용 기록의 크로스 참조 지원. 당일 작성 평가가 없으면 `[]` |
| `skin_conditions` | 피부 상태 정보. H-12 정책에 따라 사용자가 `skin_condition_agreed` 미동의 시 격리되어 저장 및 반환되지 않음(`[]`) |

- 오류: 기록 없음 또는 타인의 기록 → `404 DIARY_NOT_FOUND` · 비회원/회원 쿠키 없음 → `401 NO_USER`

### 4-35. 대체 상품(다른 제품 찾아보기) 탐색 `GET /api/products/{product_id}/alternatives` — Must (v2 D10)

🆕 v5.4 (v2 D10, `planning/12_v2-mvp-scope.md` D10).
사용자가 사용 기록에서 재구매 의사를 "없어요" 또는 "고민돼요"로 남겼을 때나 제품 상세·화장대에서 [다른 제품 찾아보기]를 눌렀을 때, 기준 제품을 제외하고 사용자가 직접 선택한 객관적 사실 조건에 맞는 대체 후보 제품 목록을 탐색합니다.
서비스가 임의로 피부 적합도를 단정하거나 추천 점수를 조작하지 않으며, 전성분·기능성 고시·알레르기 유발 성분·가격 등 사실 데이터에 기반하여 필터링합니다.

#### 요청 파라미터 (Query Parameters)
| 파라미터 | 타입 | 기본값 | 설명 |
|---|---|---|---|
| `category` | string | (선택) | 제품 카테고리 (미지정 시 기준 제품의 카테고리 자동 적용) |
| `functional` | string | (선택) | 식약처 고시 기능성 코드 (예: `FT01` 미백, `FT02` 주름개선, `FT03` 자외선차단) |
| `same_functional` | boolean | `false` | `true` 설정 시 기준 제품의 주 기능성 코드를 자동 타깃 기능성으로 지정 |
| `allergen_free` | boolean | `false` | `true` 설정 시 식약처 고시 알레르기 유발 성분(`product_allergen`)이 등록된 제품 제외 |
| `fragrance_free` | boolean | `false` | `true` 설정 시 향료 성분(표준 성분 23번 또는 원문 성분명 '향료')이 포함된 제품 제외 (전성분 미등록 제품도 안전을 위해 제외) |
| `min_price` | integer | (선택) | 최소 가격 (원) |
| `max_price` | integer | (선택) | 최대 가격 (원) |
| `sort` | string | `default` | 정렬 기준: `default`, `price_asc`(낮은 가격순), `price_desc`(높은 가격순), `name_asc`(이름순) |
| `page` | integer | `1` | 페이지 번호 (1부터 시작) |
| `size` | integer | `20` | 페이지 크기 (최대 100) |

#### 응답 본문: `ProductAlternativesOut`
```json
{
  "base_product": {
    "product_id": 101,
    "product_name": "기준 시카 크림",
    "clean_name": "시카 크림",
    "brand": "더마랩",
    "category": "lotion/cream",
    "price": 20000,
    "image_url": "/static/images/products/101.jpg"
  },
  "applied_filters": {
    "category": "lotion/cream",
    "functional": "FT01",
    "same_functional": true,
    "allergen_free": false,
    "fragrance_free": true,
    "min_price": null,
    "max_price": null,
    "sort": "default"
  },
  "items": [
    {
      "product_id": 102,
      "goods_no": "G102",
      "product_name": "수분 장벽 크림",
      "clean_name": "장벽 크림",
      "brand": "클린랩",
      "category": "lotion/cream",
      "price": 15000,
      "functional_check_status": "registered",
      "verification_status": "verified",
      "routine_step": "cream",
      "image_url": "/static/images/products/102.jpg",
      "has_fragrance": false,
      "has_allergen": false
    }
  ],
  "total": 1,
  "page": 1,
  "size": 20,
  "pages": 1
}
```

- 오류: 기준 제품을 찾을 수 없음 → `404 PRODUCT_NOT_FOUND`

### 4-36. 선택 피부 상태 정보 동의 조회 및 변경 — Must (v2 V6)

`GET /api/me/skin-consent`  
`PATCH /api/me/skin-consent`

온보딩 시작 화면(`/start`) 이후에도 사용자가 뷰티 다이어리(아카이브) 화면 등에서 [선택] 피부 상태 정보 수집·이용 동의 상태를 비동기로 확인하고, 인페이지 동의 모달을 통해 동의 상태를 즉시 변경(`true`/`false`)할 수 있는 API입니다.

#### 요청 본문 (`PATCH /api/me/skin-consent`)
```json
{
  "skin_condition_agreed": true
}
```

#### 응답 `200` (`GET` 및 `PATCH` 공통)
```json
{
  "skin_condition_agreed": true,
  "skin_condition_agreed_at": "2026-12-29T17:15:00+09:00"
}
```

- 동의 철회(`skin_condition_agreed: false`) 시 `skin_condition_agreed_at`은 `null`로 초기화됩니다.
- 오류: 비회원/회원 쿠키 없음 → `401 NO_USER` · 유효하지 않은 본문 → `422 INVALID_REQUEST`

---

## 5. 화면 주소 목록 (`pages.py`)

| 화면 | 메서드·주소 | 하는 일 | 쓰는 service (= JSON API) | 템플릿 | 폴더 | 범위 |
|---|---|---|---|---|---|---|
| S-00 서비스 시작 | `GET /` | 로그인 화면 → STEP 1 기능 소개 → STEP 2 이용 동의(화면설계서 8-1), "동의하고 시작하기" / 소셜 로그인. **사용자 쿠키가 있으면 `/home`으로 이동.** 단 `?intro=1`이면 쿠키가 있어도 시작 화면을 보여 줌(발표 시연용, 계정은 그대로) | 없음 | `features/profile/start.html` | `profile` | M7 |
| | `POST /start` | 기능 소개(STEP 1) → 동의(STEP 2)는 한 화면 안에서 나뉨(화면설계서 8-1). 동의 확인 → 비회원 사용자·쿠키 만들기 → `/home`으로 이동 (H-6). **이미 시작한 사용자(쿠키 있음)면 새로 만들지 않고 쿠키도 그대로 둔 채 `/home`으로 이동** (화장대 유지) | 없음 (`common/auth.py`) | — | `profile` | M7 |
| 내 정보 메뉴 | `GET /me` | 내 프로필·내 화장대·처리방침·전체 지우기 입구. 프로필은 하위 메뉴 | 4-12 (`profile/service.get_profile`) | `features/profile/me.html` | `profile` | 기존 M6·M7 진입 분리 |
| S-00-1 내 프로필 | `GET /profile` | 최초 시작 후 또는 내 정보 메뉴에서 프로필 입력·수정. 뒤로 가기는 `/me` | 4-12, 4-15 | `features/profile/profile.html` | `profile` | M6 |
| | `POST /profile` | 저장 후 `/vanity`로 이동 | 4-13 | — | `profile` | M6 |
| | `POST /profile/reset` | 초기화 후 `/profile`로 이동 | 4-14 | — | `profile` | M6 |
| | `POST /me/delete` | **내 정보 전체 지우기.** `confirmed`가 없으면 확인 화면("내 정보를 모두 지울까요? 프로필, 화장대 제품 12개, 루틴, 분석·비교 기록이 모두 지워지고 되돌릴 수 없어요." [모두 지우기] [취소])을 보여주고, `confirmed=yes`면 지운 뒤 `/`로 이동 | 4-22 | `common/components/confirm.html` | `profile` | M7 |
| S-00-2 개인정보 처리방침 | `GET /privacy` | 처리방침 (화면설계서 2-6-1의 ①~④ + ⑤ 쿠키 + 문의처). **동의 전에도 볼 수 있음** (사용자가 없어도 시작 화면으로 보내지 않음) | 없음 | `features/profile/privacy.html` | `profile` | M7 |
| S-01 내 화장대 (메인) | `GET /vanity` | 루틴 4개(아침·저녁·추가 1·2, 주소 `?routine=`), 그 외 보유 제품, 회피 성분 칸(자리만), 분석·교체·비교·프로필 입구 | 4-3 | `features/vanity/vanity.html` | `vanity` | M2, M3 |
| | `POST /vanity/delete` | **삭제 확인 → 삭제.** `confirmed`가 없으면 확인 화면("2개를 삭제해요. '토너 X'는 메인 루틴에도 들어 있어서 루틴에서도 빠져요." [삭제] [취소])을 보여주고, `confirmed=yes`면 삭제 후 `/vanity`로 이동. 카드 한 개 삭제와 "선택 삭제" 둘 다 이 주소 | 4-3, 4-20 | `common/components/confirm.html` | `vanity` | M2 |
| | `POST /routines/{routine_type}/add` | 루틴에 넣은 후 `/vanity?routine=`로 이동. v4.7부터 한 단계에 함께 추가(확인 화면은 서버가 409를 보낼 때만, 지금은 안 나옴). `replace=yes`면 그 단계를 이 제품으로 바꿈 | 4-6 | `common/components/confirm.html` | `vanity` | M3 |
| | `POST /routines/{routine_type}/{product_id}/remove` | 루틴에서 뺀 후 `/vanity`로 이동 | 4-7 | — | `vanity` | M3 |
| 화장대 제품 관리 (v4.7) | `GET /vanity/products/{product_id}?back_url=` | 보유 제품 한 개의 관리 정보(4-3 `owned_items` 한 줄)와 아침·저녁 선택. 화장대에 없으면 `404 NOT_IN_VANITY` | 4-3 (`vanity/service.get_vanity_product_detail`) | `features/vanity/detail.html` | `vanity` | PRD v6.0 AC-34 |
| | `POST /vanity/products/{product_id}/update` | 폼 칸 `opened_at`, `expiration_date`(날짜), `rating`(1~5, 밖이면 비움), `user_notes`, `season`, `is_stored`·`is_morning`·`is_night`(`1`/`on`이면 켬). 저장 후 `?saved=1`로 같은 화면에 303 이동. 아침·저녁을 켜면 `day`/`night` 루틴에 넣고 끄면 뺌. **JSON `PATCH` API는 만들지 않음** (폼으로 충분, PRD 요청표의 `PATCH`는 이 폼으로 대신) | 없음 | — | `vanity` | AC-34 |
| | `POST /vanity/add-multiple` | 여러 제품 한 번에 등록, 제품마다 아침·저녁 선택 (`routine_{id}_night` 등) | 4-4 | — | `vanity` | M2 |
| 제품 등록 요청 (v4.7) | `GET /products/request` | 요청 폼 | 없음 | `features/products/request.html` | `products` | AC-35 |
| | `POST /products/request` | 저장 후 `/products/request/complete`로 이동, 틀린 칸은 폼에 안내 | 4-27 | — | `products` | AC-35 |
| | `GET /products/request/complete` | 완료 화면 | 없음 | `features/products/request_complete.html` | `products` | AC-35 |
| S-00-H 홈 | `GET /home` | 검색창·카테고리 칩·등록된 제품 둘러보기(기본 정렬 앞 24개, 카드마다 화장대에 추가·비교 담기). 하단 탭 첫 번째 (H-6) | 4-1 (검색어 없음) | `features/home/home.html` | `products` | H-6 |
| S-01-2 제품 상세 | `GET /products/{product_id}` | 제품 한 개의 사실 정보(4-2)와 화장대에 추가·이 제품으로 비교하기. 없는 제품은 `PRODUCT_NOT_FOUND`(404) 안내 화면 (H-6) | 4-2 | `features/products/detail.html` | `products` | H-6 |
| 성분 검색 | `GET /ingredients?q=` | 검색 전에는 기능성 고시 성분·알레르기 유발 성분 묶음, 검색하면 결과와 [더 보기]. 카드를 누르면 성분 상세 (H-8) | 4-23 | `features/ingredients/search.html` | `ingredients` | Should (S9) |
| 성분 상세 | `GET /ingredients/{ingredient_id}` | 성분의 사실 정보(3-5 표시 3가지·다른 표기·KCIA 정의)와 이 성분이 든 제품 목록. 없는 성분은 `INGREDIENT_NOT_FOUND`(404) 안내 화면 (H-8) | 4-24 | `features/ingredients/detail.html` | `ingredients` | Should (S9) |
| 제품 탐색 | `GET /search?purpose=explore&q=&category=` | 홈에서 하는 일반 제품 검색. 카드에 화장대에 추가·비교 담기 (H-6) | 4-1 | `features/products/search.html` | `products` | H-6 |
| S-01-1 제품 검색·등록 | `GET /search?purpose=vanity&q=` | 결과 카드의 추가 버튼이 `product_id`로 `POST /vanity/add` → `/vanity`, 루틴 미지정 | 4-1 | `features/products/search.html` | `products` | M1, M2 |
| | `GET /vanity/add?product_id=` | 이전 링크 호환용 추가 확인. 제품 카드·추가 버튼만 표시하고 루틴 선택 없음. GET은 저장하지 않음 | 4-2, 4-3 | `features/vanity/add.html` | `vanity` | M2, M3 |
| | `POST /vanity/add` | 화장대에만 추가 후 `/vanity`로 이동. 루틴은 비워 두며 전송된 `routine_types`도 적용하지 않음 | 4-4 | — | `vanity` | M2, M3 |
| 통합 분석 탭 → 루틴 분석 진입 | `GET /analysis` | 메인·서브 1·서브 2 루틴을 조회해 분석할 루틴 선택. 조회만으로 분석·저장하지 않음 | 4-3 (`vanity/service.get_vanity`) | `features/analysis/home.html` | `analysis` | M4 진입 |
| S-02 루틴 분석 실행 | `POST /analysis/routine` | 분석·저장 후 `/analysis/{analysis_id}`로 **이동** | 4-8 | — | `analysis` | M4 |
| S-02-1 교체할 제품 고르기 | `GET /replace?routine_type=&category=` | ① 루틴 고르기 ② 바꿀 단계 고르기 (둘 다 고르면 ③ `/search?purpose=replace&routine_type=&category=`로 303 이동, v2.6 서버 있음). 화면에 주는 값: 4-3 내 화장대 + 고른 `routine_type` | 4-3 | `features/analysis/replace.html` | `analysis` | M10 |
| | `GET /search?purpose=replace&routine_type=&category=&q=` | ③ 같은 카테고리 제품만 검색. 카드에 "이 제품으로 바꿔 분석하기" | 4-1 | `features/products/search.html` | `products` | M10 |
| | `POST /analysis/replace` | 분석·저장 후 `/analysis/{analysis_id}`로 이동 | 4-9 | — | `analysis` | M10 |
| S-02 루틴 분석 결과 | `GET /analysis/{analysis_id}` | 저장된 결과. 새로고침·뒤로 가기·주소 다시 열기 모두 안전 | 4-10 | `features/analysis/result.html` | `analysis` | M4, M5 |
| S-03 제품 간 비교 — 담기 | `GET /search?purpose=compare&base_product_id=&product_ids=&q=` | 기준 지정·제품 담기, 담은 목록, `비교하기` | 4-1 | `features/products/search.html` | `products` | M8 |
| S-03-1 제품 간 비교 — 표 | `POST /compare` | 비교 표를 만들어 저장한 뒤 `/compare/{comparison_id}`로 **이동** | 4-11 | — | `analysis` | M8 |
| | `GET /compare/{comparison_id}` | 저장된 비교 표. 새로고침·주소 다시 열기 안전 | 4-18 | `features/analysis/compare.html` | `analysis` | M8 |
| 비교 표 다운로드 | `GET /compare/{comparison_id}/download` | 본인 저장 결과의 독립 HTML 첨부 파일. 모든 제품·전성분·연구 요약 포함, 토글 모두 펼침. `Cache-Control: private, no-store`. 없는 기록·남의 기록은 404 | 4-18 | `features/analysis/comparison_download.html` | `analysis` | Must |
| S-04 내 기록 | `GET /history` | 루틴 분석·제품 간 비교 기록 목록 (최근 순). 누르면 `/analysis/{id}` 또는 `/compare/{id}` | 4-19 | `features/analysis/history.html` | `analysis` | Should |
| | `POST /history/{kind}/{id}/delete` | 기록 삭제. `confirmed`가 없으면 확인 화면("이 기록을 삭제할까요? 삭제하면 다시 볼 수 없어요." [삭제] [취소]), `confirmed=yes`면 삭제 후 `/history`로 이동 | 4-21 | `common/components/confirm.html` | `analysis` | Should |

- **검색 화면 하나를 네 곳에서 재사용합니다.** `purpose` 값에 따라 결과 카드의 버튼만 바뀝니다:
  - `explore` → 홈에서 하는 일반 탐색. "화장대에 추가"·"비교 담기" (H-6)
  - `vanity` → "화장대에 추가" (S-01-1)
  - `replace` → "이 제품으로 바꿔 분석하기" (S-02-1, `category`로 검색 결과를 거름)
  - `compare` → 기준이 없으면 "기준으로 지정", 있으면 "비교에 담기" (S-03). 기준 포함 3개가 되면 담기 버튼을 숨김
  - `purpose`가 없으면 `compare`로 봅니다.
- 제품 간 비교에서 **지정한 기준과 담은 제품은 주소의 `base_product_id`, `product_ids` 값으로 계속 들고 다닙니다.** 검색어를 바꿔도 유지되고, JavaScript 없이 동작합니다.
- **사용자 쿠키가 없으면** 사용자 정보가 필요한 화면 주소(`/home`, `/products/{id}`, `/ingredients`, `/me`, `/profile`, `/analysis`, `/vanity`, `/search`, 저장 결과 등)는 `/`(시작)로 보냅니다. `/privacy`는 동의 전에도 볼 수 있습니다. 쿠키가 있는 재방문 사용자가 `/`에 오면 `/home`으로 보냅니다.
- HTML `<form>`은 `GET`과 `POST`만 보낼 수 있어서, 삭제·빼기·초기화는 `POST .../delete`, `.../remove`, `.../reset` 주소를 씁니다.
- **루틴 분석은 "실행(POST) → 결과 주소로 이동(GET)" 두 단계**입니다. POST 주소에서 결과 화면을 바로 그리면 새로고침할 때 "양식 다시 제출" 경고가 뜨고 분석이 또 실행되기 때문입니다. FastAPI에서는 `RedirectResponse(url, status_code=303)`로 이동시킵니다.
- **제품 간 비교도 "실행(POST) → 결과 주소로 이동(GET)" 두 단계**입니다 (12-10부터 기록을 저장하므로 루틴 분석과 같음).
- **확인 화면(`confirm.html`)은 아무것도 바꾸지 않습니다.** 확인 버튼이 같은 주소로 `replace=yes` 또는 `confirmed=yes`를 붙여 다시 보낼 때만 바뀝니다. [취소]는 서버가 정한 `cancel_url`로 가는 링크입니다 (화장대 삭제 `/vanity`, 루틴 교체 해당 루틴, 내 정보 삭제 `/me` 또는 `/profile`). JavaScript 없이 동작합니다.
- 결과 화면에서 다른 사람의 결과이거나 없는 결과면 안내 화면에 "분석 결과를 찾을 수 없어요."(비교는 "비교 기록을 찾을 수 없어요.")를 보여줍니다.
- 화면 담당 폴더는 공통규칙 3.1 표를 따릅니다. 첫 화면은 홈(`/home`, S-00-H)이고, 홈 화면 주소는 `backend/features/products/pages.py`에 둡니다 (`home` 폴더는 따로 만들지 않음, 12-13 H-6).
- 오류(`PRODUCT_NOT_FOUND` 등)가 나면 화면 주소는 JSON 대신 **안내 화면**(`frontend/common/components/error.html`)을 보여줍니다.

**12-18 HTML 화면 연결 보충 (JSON API 응답·분석 판정은 유지)**
- 비교 검색의 X는 해당 번호만 제거해요. 기준 A를 제거하면 남은 첫 번호를 새 기준으로 올리고 나머지를 `product_ids`에 유지해요.
- 제품 상세는 검증된 내부 `back_url`에서 비교 선택을 읽어 `compare_url`을 만들어요. 교체 검색에서 왔고 루틴·카테고리가 유효하면 `replacement_context`를 전달해 [이 제품 넣어 점검하기]가 기존 `POST /analysis/replace`를 호출해요.
- `POST /compare`의 선택 `return_url`은 `/analysis/[0-9]+`만 허용하고 `/compare/{id}?return_url=...`로 전달해요. `GET /compare/{id}`가 다시 검증해 뒤로가기 주소로 사용해요. 외부 URL은 무시해요. 저장 JSON에는 복귀 주소를 추가하지 않아요.
- `/analysis`는 기본 내 루틴 점검이에요. 모바일은 메인만 기본 펼침, 명시된 탭·루틴 복귀는 유지해요. 요약의 제품 종류 표시는 루틴 단계 순서이며 저장된 판정·값은 바꾸지 않아요.
- 비교 화면 배치·원료적 효능 5행·근거 토글·전체 HTML 다운로드 표시는 화면설계서 8-10을 따라요.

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
| | `age_confirmed` | 체크박스 | `on` | 같은 화면에 "만 14세 이상만 이용할 수 있어요" |
| | `skin_condition_agreed` | 체크박스 (선택) | `1` (또는 `on`) | 미체크 시 `0`: 미동의로 저장(피부 상태 정보 저장 제한 격리), 정상 시작 |
| `POST /profile` | `nickname` | 한 줄 글자 (최대 20자) | 닉네임 | `null`로 저장 |
| | `skin_type` | 라디오 (하나 선택) | 공통규칙 1.5 `skin_type` 코드 | 같은 화면에 "피부 타입을 골라 주세요" |
| | `sensitivity` | 라디오 (하나 선택) | 공통규칙 1.5 `sensitivity` 코드 | 같은 화면에 "민감도를 골라 주세요" |
| | `skin_concerns_agreed` | 체크박스 | `on` | `false`: 피부 고민을 저장하지 않고 지움. 피부 고민을 골랐으면 같은 화면에 "피부 고민을 저장하려면 동의에 체크해 주세요" |
| | `skin_concerns` | 체크박스 (여러 개) | 공통규칙 1.5 `skin_concerns` 코드 | `[]`로 저장 |
| | `skin_concerns_other` | 한 줄 글자 (최대 50자) | 직접 입력 내용 | `skin_concerns`에 `other`가 없으면 무시 |
| `POST /profile/reset` | (없음) | 버튼만 | — | — |
| `POST /me/delete` | `confirmed` | 숨김 값 (확인 화면의 [모두 지우기]) | `yes` | 확인 화면을 보여줌 |
| `GET /vanity/add` | `product_id` | 숨김 값 (검색 결과 카드마다) | 제품 번호 | 오류 `INVALID_REQUEST` |
| `POST /vanity/add` | `product_id` | 숨김 값 | 제품 번호 | 오류 `INVALID_REQUEST` |
| | `routine_types` | 체크박스 (여러 개) | `main` / `sub1` / `sub2` | `[]` → 그 외 보유 제품 |
| `POST /vanity/delete` | `product_ids` | 체크박스 (여러 개, "선택 삭제") 또는 숨김 값 (카드 한 개 삭제) | 제품 번호 | 같은 화면에 "삭제할 제품을 골라 주세요" |
| | `confirmed` | 숨김 값 (확인 화면의 [삭제]) | `yes` | 확인 화면을 보여줌 |
| `POST /routines/{routine_type}/add` | `product_id` | 숨김 값 (그 외 보유 제품 카드마다, 루틴 고르는 버튼 3개) | 제품 번호 | 오류 `INVALID_REQUEST` |
| | `replace` | 숨김 값 (확인 화면의 [바꾸기]) | `yes` | 자리에 다른 제품이 있으면 확인 화면 |
| `POST /routines/{routine_type}/{product_id}/remove` | (없음) | 버튼만 | — | — |
| `POST /analysis/routine` | `routine_type` | 라디오 또는 루틴마다 버튼 | `main` / `sub1` / `sub2` | 오류 `INVALID_REQUEST` |
| `GET /replace` | `routine_type` | 라디오 | 루틴 | ① 루틴 고르기 화면 |
| | `category` | 라디오 (제품이 있는 단계만) | 루틴 단계 값 | ② 단계 고르기 화면 |
| `POST /analysis/replace` | `routine_type`, `category` | 숨김 값 | 고른 루틴·단계 | 오류 `INVALID_REQUEST` |
| | `new_product_id` | 숨김 값 (카드마다) | 새 제품 번호 | 오류 `INVALID_REQUEST` |
| `GET /search` | `q` | 검색창 | 검색어 | 전체 목록 또는 빈 결과 |
| | `purpose` | 숨김 값 | `explore` / `vanity` / `replace` / `compare` | `compare`로 봄 |
| | `routine_type`, `category` | 숨김 값 (`replace`일 때) | 고른 루틴·단계 | — |
| | `routine` | 숨김 값 | `main` / `sub1` / `sub2` (빈 루틴 칸에서 `purpose=vanity`로 진입) | 일반 보유 제품 등록. 서버 입력이 아니라 검색 템플릿에서 읽어 JSON API의 `routine_types`로 전달 |
| | `base_product_id` | 숨김 값 (`compare`일 때) | 기준 제품 번호 | 기준 아직 없음 |
| | `product_ids` | 숨김 값 (여러 개, `compare`일 때) | 담은 제품 번호 (최대 2개) | 담은 것 없음 |
| `GET /ingredients` | `q` | 검색창 | 성분 검색어 | 검색 전 처음 화면(묶음) |
| `POST /compare` | `base_product_id` | 숨김 값 | 기준 제품 번호 | 오류 `INVALID_REQUEST` |
| | `product_ids` | 숨김 값 (여러 개) | 담은 제품 번호 (1~2개) | 오류 `INVALID_REQUEST` |
| | `return_url` | 숨김 값 (선택, `POST /compare`) | `/analysis/숫자` 형식만 허용. 비교 결과 주소의 쿼리로 전달해 원래 분석 결과로 복귀 | 일반 비교 검색으로 복귀 |
| `POST /auth/logout` | (없음) | 버튼만 | — | — |

- 폼으로 받은 값이 틀렸을 때(`INVALID_REQUEST` 등) 화면 주소는 JSON이 아니라 **같은 화면에 안내 문구**를 보여줍니다.
- 🔶 (12-11 M) 화면에서 보통 막히는 경우의 `POST /profile` 문구: 닉네임 21자 이상 → `errors.nickname` "닉네임은 20자까지 쓸 수 있어요", 직접 입력 51자 이상 → `errors.skin_concerns_other` "직접 입력은 50자까지 쓸 수 있어요", 목록에 없는 피부 고민 코드 → `errors.skin_concerns` "선택지에 없는 피부 고민이에요". 템플릿 입력칸에 `maxlength`를 두면 거의 보이지 않습니다.
- `PUT /api/profile`(4-13)이 `422 INVALID_REQUEST`일 때 `message`에는 위 화면 문구 중 첫 번째가 들어갑니다 (12-11).

### 5-2. 템플릿에 넘기는 값 (✅ 2026-12-11)

`pages.py`가 템플릿에 넘기는 값의 이름입니다. H는 템플릿에서 이 이름을 그대로 씁니다 (공통규칙 1장 "템플릿에 넘기는 값의 이름은 API 명세서의 응답 모양을 그대로").

**규칙**
1. 그 화면의 **주 API 응답은 맨 위 이름을 그대로 펼쳐서** 넘깁니다. 예: S-01은 4-3 응답이라 템플릿에서 `vanity_count`, `routines`, `other_products`를 바로 씁니다.
2. 다른 API에서 오는 값은 **이름을 붙여서** 넘깁니다. 예: S-00-1의 선택지(4-15)는 `options`.
3. 결과 화면은 저장된 응답 전체를 `result`로 감싸서 넘깁니다 (`result.routine_report`, `result.columns`). 내 정보 메뉴는 프로필 응답을 `profile`로 감쌉니다. 이를 제외한 주 응답은 1번대로 펼칩니다.
4. 입력 안내 문구는 `errors`로 넘깁니다. 입력칸 `name`(5-1) → 문구. 문제가 없으면 `{}`. 예: `errors.skin_type` = "피부 타입을 골라 주세요"

| 화면 | 템플릿 | 넘기는 값 |
|---|---|---|
| S-00 시작 | `features/profile/start.html` | `errors` |
| S-00-H 홈 | `features/home/home.html` | 🆕 v3.8 `has_products`(화장대 등록 여부, bool), `vanity_count`(화장대 제품 수), `main_routine`(메인 루틴 데이터 dict, 없으면 null), `active_steps`(메인 루틴 등록 단계 목록), `functional_tags_summary`(기능성 요약 태그 목록), `today_diary`(오늘 날짜 및 기록 상태 dict) |
| S-00-E 탐색 | `features/products/search.html` (`/explore`) | 🆕 v3.8 `items`(브랜드당 최대 2개 골고루 큐레이션된 제품 목록), `total`, `page`, `size`, `purpose="explore"`, `vanity_product_ids`, `featured_ingredients` |
| S-01-2 제품 상세 | `features/products/detail.html` | `product` = 4-2 응답 전체(카드는 `product.product`), `in_vanity`, 검증된 `back_url`(기본 `/search?purpose=explore`), `compare_url`(비교 검색의 기존 선택 유지·중복 방지·3개 제한), `replacement_context`(교체 검색에서 온 경우 `{routine_type, category}`, 아니면 `null`). 4-2 응답을 펼치지 않고 감싸는 예외 |
| 성분 검색 (S9) | `features/ingredients/search.html` | 4-23 응답 펼침(`items`, `total`, `page`, `size`, 검색 전에는 빈 목록), `q`, `has_more`, `next_page_url`([더 보기] 주소), `functional_ingredients`·`allergen_ingredients`(검색 전 처음 화면 묶음, 3-5 카드 목록. 검색 중에는 `[]`) |
| 성분 상세 (S9) | `features/ingredients/detail.html` | 4-24 응답 펼침(`ingredient`, `aliases`, `kcia_definition`, `products`, `page`, `size`), `has_more`, `next_page_url`(제품 [더 보기] 주소), `vanity_product_ids`, `back_url`(`/ingredients`) |
| 내 정보 메뉴 | `features/profile/me.html` | `profile` = 4-12 응답 전체(닉네임이 없으면 기본 안내), 🆕 v3.8 `recent_records`(최근 분석/비교 기록 5건 목록) |
| 통합 분석 탭 → 루틴 분석 진입 | `features/analysis/home.html` | 4-3 응답 펼침(`routines`, `other_products`, `vanity_count`), 현재 화면은 `routines` 사용 |
| S-02 루틴 분석 결과 | `features/analysis/result.html` | `result` = 저장된 4-10 `IntegratedResult` 전체 |
| S-03-1 비교 결과 | `features/analysis/compare.html` | `result` = 저장된 4-18 `ComparisonResult` 전체. 공통 비교 표에는 `columns = result.columns` 전달. `analysis_return_url`은 쿼리 `return_url`이 `/analysis/숫자`일 때만 전달하며 아니면 `null` |
| S-00-1 프로필 | `features/profile/profile.html` | 4-12 응답 펼침(`nickname`, `skin_type`, `sensitivity`, `skin_concerns_agreed`, `skin_concerns`, `skin_concerns_other`, `updated_at`), `options`(4-15), `errors` |
| S-01 내 화장대 | `features/vanity/vanity.html` | 4-3 응답 펼침(`routines`, `other_products`, `vanity_count`), `nickname`(4-12), `owned_groups`(보유 전체를 카테고리별로 묶음, 각 항목 `product`, `routine_types`). 🔶 (12-11 M) `routine`(지금 루틴 탭 `main`/`sub1`/`sub2`, 주소 `?routine=`), `mode`(`select`면 선택 삭제 화면 8-5, 아니면 `null`), `select_groups`(select일 때만: `[{category, items: [{product, routine_types}]}]`), `errors`(`product_ids`: "삭제할 제품을 골라 주세요"). 카테고리·루틴 한글 이름은 모든 템플릿에서 `CATEGORY_LABELS[...]`, `ROUTINE_LABELS[...]` |
| 이전 링크 추가 확인(호환용) | `features/vanity/add.html` | `return_to` (검증된 이전 검색 화면 주소, 없거나 부적절하면 `/search?purpose=vanity`). 🔶 (12-11 M) `product`(카드), `already_in_vanity`, `can_use_routine`(5단계 밖이면 `false`), `slots`(`[{routine_type, current_product}]`, 비어 있으면 `current_product: null`, 5단계 밖이면 `[]`) |
| S-01-1·S-03 제품 검색 | `features/products/search.html` | **replace일 때** `current_product`(고른 루틴·카테고리에 있는 현재 제품 카드, 없으면 `null`). 같은 제품은 선택할 수 없도록 표시.  🔶 (12-11 M) 4-1 응답 펼침(`items`, `total`, `page`, `size`), `q`, `purpose`, `has_more`, `next_page_url`([더 보기] 주소), `vanity_product_ids`(vanity·explore: 이미 화장대에 있는 번호), `category`·`routine_type`(replace). **compare일 때만** `base_product`(기준 카드 또는 `null`), `compare_products`(담은 카드), `can_add`, `compare_ready`, `action_urls`(제품 번호 → "기준으로 지정"/"비교에 담기" 주소, 없으면 버튼 숨김), `remove_urls`(제품 번호 → [빼기] 주소). 주소는 서버가 만들어 넘기므로 템플릿에서 조립하지 않음. 🆕 v3.2 **explore(홈 검색)일 때만** `ingredient_items`(검색어에 이름·영문·다른 표기가 맞는 성분 카드 최대 4개, 3-5 모양. 4-23과 같은 방식, 흔한 이름 포함. 누르면 `/ingredients/{ingredient_id}`), `ingredient_total`(맞는 성분 수), `ingredient_search_url`("성분 더 보기" 주소 `/ingredients?q=`, 맞는 성분이 없으면 `null`). 다른 `purpose`·검색어 없음이면 `[]`·`0`·`null` (S9, 홈 검색창에서 성분도 찾기). 🆕 v3.2 **explore 제품 결과(`items`·`total`)에는 검색어로 찾은 성분(많은 제품에 든 순서로 상위 10개)이 전성분에 든 제품도 들어가요.** 제품명·브랜드로 맞은 제품이 먼저, 그다음 성분으로 맞은 제품. 제품마다 `matched_ingredient`: 성분으로만 맞으면 전성분에서 가장 앞에 나오는 맞은 성분의 표준 이름(화면에 "○○ 포함"), 제품명·브랜드로 맞으면 `null`. 예: "히알루론산" → 977개, "구연산" → 412개. 다른 `purpose`와 JSON API 4-1은 지금처럼 제품명·브랜드만 |
| S-02-1 교체할 제품 고르기 | `features/analysis/replace.html` | 4-3 응답 펼침(`routines`, `other_products`, `vanity_count`), `routine_type`(고른 루틴 또는 `null`). 제품이 있는 단계만 선택 가능 |
| S-00-2 개인정보 처리방침 | `features/profile/privacy.html` | 🔶 (12-11 M) `terms_version`(문구 버전), `contact`(문의처, ❓ 정하기 전에는 `null` → 화면에 "준비 중"처럼). 본문 ①~④는 화면설계서 2-6-1 문구를 템플릿에 그대로 씀 |
| 공통 확인 화면 (화면설계서 7-4) | `common/components/confirm.html` | 🔶 (12-11 M) `message`(질문 문장), `action`(확인 버튼이 POST할 주소), `confirm_label`(확인 버튼 글자), `hidden`(확인 버튼과 같이 보낼 숨김 값 목록 `[{"name", "value"}]`, 같은 이름 여러 번 가능), `cancel_url`([취소] 링크) |

### 5-3. 화면설계서 v5.0 연결 현황 (2026-12-16)

| 구분 | 프론트·백엔드 연결 | 현재 상태 |
|---|---|---|
| 모바일 상단·PC 상단 바 | `base.html`, `app.css`, `responsive.css`, `is_root_page`·`active_tab` | 모바일 심볼·제목·내 정보 한 줄 / PC 로고·상단 탭, 새 API·DB 필드 없음 |
| 주 메뉴 5개(모바일 하단·PC 상단) | 홈 `/home`, 탐색 `/explore`, 화장대 `/vanity`, 분석 `/analysis`(그 안에 [루틴 분석]·[제품 간 비교] 두 하위 메뉴), 마이 아카이브 `/me` (🆕 12-17 5개 탭 분리) | 연결 완료 (12-17 홈·탐색 분리) |
| 내 정보 → 내 프로필 | `profile/pages.py`: `/me` → `profile/service.get_profile`, 입력은 `/profile` | 연결 완료. 최초 시작 후 `/profile`로 가는 흐름 유지 |
| 루틴 분석 루틴 선택 | `analysis/pages.py`: `/analysis` → `vanity/service.get_vanity` | 연결 완료. 루틴 2개 이상일 때 실행 버튼, 부족하면 구성 안내 |
| 공통 성분 분석 | `POST /analysis/routine` / `POST /api/analysis/routine` → 같은 `analysis/service.analyze_routine` | 구현. `Analysis_Run`에 결과 저장, 화면은 303으로 결과 주소 이동 |
| 분석 결과 재조회 | `GET /analysis/{analysis_id}` / `GET /api/analysis/{analysis_id}` | 구현. 저장값 그대로 조회, 본인 기록만 접근 |
| 제품 간 비교 | `POST /compare` / `POST /api/compare` → 같은 `analysis/service.compare` | 구현. 기준 포함 2~3개, `Comparison_Run` 저장 후 결과 화면 이동 |
| 비교 결과 재조회 | `GET /compare/{comparison_id}` / `GET /api/compare/{comparison_id}` | 구현. 본인 기록만 접근, 기준 제품이 첫 열 |
| 기능성 중복 (J1) | `analysis/service.overlap_report` → `functional.functional_overlap` (verified 태그만) | **구현 (12-13, v2.5)**. 고른 루틴 분석 결과 화면은 12-16에 새 표로 바꿈 (v3.6, `routine_matrix.html`) |
| 루틴 분석 #2·#3 (교체 분석) | `POST /analysis/replace` / `POST /api/analysis/replace` → `analysis/service.analyze_replace`, `GET /replace` | **서버·화면 구현 완료**. 12-16: `replace.html`에서 루틴·제품 선택 → 현재 제품을 보여 주는 검색 → VS 카드와 바꾼 루틴 분석·두 제품 비교 탭 |
| 기록 목록·소셜 로그인 | Should로 설계된 주소·계약은 해당 절 참고 | 이 표는 문서의 계약이 곧 구현 완료를 뜻하지 않음 |

- `is_root_page`, `show_header`, `active_tab` 등은 템플릿의 표시 설정이며 JSON API 필드가 아닙니다. 최상위 화면은 큰 왼쪽 제목, 하위 화면은 뒤로 가기가 있는 작은 제목줄입니다.
- 상단 디자인 참고 근거와 수치는 **화면설계서 9장**이 원본입니다. 외부 디자인 가이드를 따른다는 이유로 API·동의·분석 규칙을 바꾸지 않습니다.
- 검증: 기능 테스트 108개 통과 (12-13 기준 **167개**: 기능성 중복 J1·루틴 분석 #2·#3 포함). 루틴 조회 시 미실행, 미매핑·누락 처리, 결과 저장·재현, 다른 사용자 접근 차단 포함. 모바일 프로필·검색 및 PC 검색을 브라우저에서 확인했습니다. 실제 휴대폰 키보드·전체 운영 환경과 M의 서버 코드 리뷰는 별도 확인이 필요합니다.
- 새 화면 주소는 이미 구현했으므로 추가 연결 요청이 아닙니다. H 요청 H-1은 문서 동기화 내용을 바탕으로 **서버 코드 검토**가 남은 상태입니다.

- 나머지 화면은 그 화면의 `pages.py`를 만들 때 이 표에 줄을 더합니다.
- **개발용 미리보기:** `pages.py`가 아직 없어도 `/dev/preview/<화면>`에서 이 값과 같은 가짜 데이터로 템플릿을 볼 수 있습니다 (`backend/dev/samples/`, README "화면 미리보기"). 진짜 `pages.py`도 같은 이름으로 넘기므로 템플릿을 고칠 필요가 없습니다.

---

- **등록·루틴 연결 (2026-12-16)**: 일반 `purpose=vanity`는 선택 모음에 담은 뒤 제품마다 `POST /api/vanity` (`product_id`)로 순차 등록합니다. 성공한 제품은 유지하고 실패한 제품만 모음에 남깁니다. 전체 일괄 저장 API는 추가하지 않습니다. `purpose=explore`는 같은 API로 즉시 등록합니다. 빈 루틴 칸에서 `routine`을 받아 들어오면 새 제품은 `routine_types: [routine]`을 함께 보내고, 이미 보유한 제품은 `POST /api/routines/{routine}/items`로 넣습니다. 자리가 차 있으면 확인 후 `replace: true`로 다시 요청합니다. 기존 폼 주소는 호환용으로 유지합니다. 보유 전체 목록은 `owned_groups`로 전달합니다. JSON API 계약은 그대로입니다.

### 5-4. 반응형 표시·이동·검색 규칙 (2026-12-11, 사용자 요청)

- 메뉴 주소는 동일하고 모바일 하단 탭 / PC(900px 이상) 상단 탭으로 표시합니다. 화면 크기에 따른 새 API·DB 필드는 없습니다.
- `GET /search`: 검색어 `q`가 없거나 공백이고 카테고리도 없으면 `items=[]`, `total=0`으로 안내를 표시하며 전체 카탈로그를 나열하지 않습니다. 검색어 또는 카테고리가 있으면 기존 제품 검색 서비스를 사용합니다. 비교 선택(`base_product_id`, `product_ids`)은 검색어가 없어도 유지합니다. **`GET /api/products`의 검색어 없는 목록 계약은 변경하지 않습니다.**
- 이전 `GET /vanity/add` 호환용 추가 확인 주소를 사용하는 경우에만 현재 `/search`의 검색어·페이지를 URL 인코딩한 선택 쿼리 `return_to`로 전달합니다. `GET /vanity/add`는 scheme·netloc 없는 `/search` 경로만 허용하고 역슬래시·제어문자·외부 주소·다른 경로는 기본 검색 화면으로 대체합니다. 검증된 값을 템플릿 `return_to`로 넘깁니다. 추가 성공 후 화장대로 가는 동작은 기존과 같습니다.
- 검색의 이전/다음 페이지는 검색어·목적·비교 선택을 유지합니다. 비교 결과의 뒤로 가기는 저장된 결과의 기준·선택 제품을 포함한 검색 주소를 사용합니다.
- `POST /me/delete`의 선택 폼 필드 `return_to`: `/me` 또는 `/profile`만 허용, 기본 `/profile`. 삭제 확인의 취소 주소로만 사용하며 삭제 실행·권한·보관 기준은 변경하지 않습니다. `/me` 메뉴는 `/me`를 전달합니다.
- 하위 화면 홈은 `/vanity`. 프로필 뒤로 가기는 `/me`, 분석 결과는 `/analysis`. 처리방침은 동일 출처의 이전 화면으로 돌아가고 직접 방문은 `/`로 갑니다 (JS가 없으면 `/`).
- HTML 검색의 `category`는 `CATEGORY_LABELS`에 있는 기존 5개 코드만 허용하며 vanity/compare/replace 모두 검색어와 함께 적용합니다. 카테고리 단독 조회도 가능합니다. 글자 입력 즉시(한글은 조합 완료 시) 결과 부분만 갱신하며 한국어 조합·요청 취소·오류 안내를 처리합니다. JS 없이 GET 검색도 동일합니다.
- 검색 UI는 `/search` 안의 카테고리 내장 검색창과 `#product-search-panel` 드롭다운입니다. 클릭/입력 시 검색창 아래에 표시하고, AJAX는 `#search-results`만 교체합니다. 바깥 클릭·Esc로 닫으며 브라우저 뒤로가기는 일반 페이지 이동을 유지합니다. 제품 담기·페이지 이동은 기존 GET 주소로 조건·선택을 유지합니다. 별도 모달·하단 선택 완료 버튼은 없습니다. 새 엔드포인트·응답 필드·DB 변경은 없습니다.
- 모바일 최상위 상단은 심볼·화면 제목·내 정보(`/me`) 링크 한 줄, PC는 기존 로고·상단 탭입니다.
- 시작 화면 소셜 로그인 HTML·스타일·기존 안내 동작은 그대로 유지합니다.

## 6. 화면별 상세 동작

화면마다 보이는 것, 버튼과 이동, 빈 상태·예외는 **화면설계서 8장**(`docs/planning/02_screen-design.md`, 관리: H)이 원본입니다 (2026-12-11 옮김). 화면에 새 값이나 동작이 필요하면 H가 요청함으로 M에게 알리고, M이 이 문서 4장·5장을 고칩니다.

아래 결과 문구는 분석 규칙(3-4)과 함께 정해지므로 이 문서에 둡니다. 화면설계서 8-8이 이 표를 가리킵니다.

**루틴 분석 결과 문구 (공통규칙 1.4의 쓰지 않는 표현을 지킴)**

| 경우 | 문구 예시 |
|---|---|
| `overlap_found` (v2.5) | "루틴 제품 N개에 같은 기능성 태그나 기능성 성분이 함께 있어요." (N = 겹친 태그·성분이 있는 제품 수) |
| 공통 성분과 기능성이 **모두** 겹침 | "보유 제품과 성분 및 기능 분류가 겹치는 부분이 있습니다. 추가 구매가 필요한지 다시 확인해 보세요." (공통규칙 1.4) |
| `no_overlap` (v2.5) | "같은 기능성 태그나 기능성 성분이 2개 이상 제품에 있지 않아요." (보유 데이터 기준임을 함께 표시) |
| `partial` (v2.5) | "전성분 정보가 없는 제품이 있어, 확인한 제품 안에서 보여 드려요." + 빠진 목록 |
| `pending` (v2.5) | "제품을 2개 이상 담으면 분석할 수 있어요." + 이유 (`not_enough_products`, `routine_empty` 등) |
| 고른 루틴 분석 결과 화면 순서 (v3.6) | 결과 한 줄 → ① 분석한 제품 → ② 기능성 태그와 성분 → ③ 전성분 → 확인하지 못한 것. 휴대폰은 겹치는 기능성 카드를 먼저 보여 주고 나머지는 접어 둠 (화면설계서 8-8) |
| 교체 분석 결과 화면 순서 (v3.6) | 원래 쓰던 제품 VS 새 제품 카드(`replacement`) → 탭 2개. **바꾼 루틴 분석**: `replaced_report`, 위 "고른 루틴 분석 결과 화면"과 같은 형식. **두 제품 비교**: `pair_comparison`의 다른 점 → 아직 비교할 수 없는 것 → 같은 점 → 성분 비교 → 원래 쓰던 제품에서 확인하지 못한 것 → 비교 표 전체 (접기) |
| #2가 있을 때 | "토너를 ○○에서 △△로 바꾸면 이렇게 돼요." (사실만. "좋아져요", "추천" 금지) |

---

## 7. 이 문서에서 팀이 확인할 것

> **결정표는 [`docs/planning/03_api-decisions.md`](planning/03_api-decisions.md)에 있습니다.** 아래 표는 문서 안 위치를 찾을 때 씁니다.

### 7-1. 제안과 결정 기록

**v0.7 제안 → 12-10 결정 (결정표 F)**

| # | 제안 | 결정 | 위치 |
|---|---|---|---|
| 1 | 시작 화면에서 정책 동의, 동의할 때 비회원을 만듦 | ✅ 정책 동의 받음 (화면설계서 2-6) | 1-1, 5 |
| 2 | 자리에 제품이 있으면 막고 "먼저 빼 주세요" | ✅ **바꿀지 물어보기(ⓑ)로 변경**: `replace` 값, `ROUTINE_STEP_OCCUPIED`의 `details` | 4-4, 4-6, 5 |
| 3 | 화장대 삭제 = 모든 루틴에서 빠짐 / 루틴에서 빼기 = 화장대에 남음 | ✅ 유지 + **여러 개 골라 삭제(4-20)** 추가, 삭제 전 확인 | 4-5, 4-7, 4-20, 5 |
| 4 | 추가한 제품은 먼저 그 외 보유 제품으로 | ✅ **추가할 때 넣을 루틴을 고르도록 변경** (`routine_types`, 안 고르면 그 외 보유 제품) | 4-4, 5 |
| 5 | 바꿔서 분석은 실제 루틴을 바꾸지 않음 | ✅ 추천 OK | 4-9 |
| 6 | 비교 표는 저장하지 않음 | ✅ **저장으로 변경** + 내 기록 목록 (4-11, 4-18, 4-19) | 4-11, 5 |
| 7 | 닉네임 최대 20자 | ✅ 추천 OK | 4-13 |
| 8 | 비교 표가 좁으면 가로로 밀어 보기 | ✅ 추천 OK | 6 |

**v0.8 새 제안 (결정표 G)**

| # | 제안 | 위치 |
|---|---|---|
| G1 | 내 기록 목록(S-04)은 Should, 비교 기록 저장은 Must → ✅ 추천 OK | 4-19, 5 |
| G2 | 내 기록은 최대 50개, 기록 지우기는 만들지 않음 → ✅ **기록 삭제 추가**(4-21), 목록 50개는 유지 | 4-19, 4-21 |
| G3 | 여러 개 삭제는 `POST /api/vanity/delete` (본문에 `product_ids`), 전부 지우거나 하나도 안 지움 → ✅ 추천 OK | 4-20 |
| G4 | 확인 화면(바꾸기·삭제)은 JavaScript 없이 확인 화면 → 같은 주소에 `replace=yes`/`confirmed=yes`로 다시 보내기 → ✅ 추천 OK | 5 |

**남은 작은 제안 → ✅ 12-10 모두 추천 OK (결정표 H)**

| # | 제안 | 위치 |
|---|---|---|
| H1 | 비회원 데이터를 회원으로 옮긴 뒤 비회원 쿠키는 지움 (Should, 소셜 로그인 때) ✅ | 1-1 |
| H2 | 피부 고민 "기타" 직접 입력은 "기타"를 체크했을 때만 저장, 최대 50자 ✅ | 4-13, 6 |
| H3 | 화면 주소에서 오류가 나면 공통 안내 화면 `frontend/common/components/error.html`을 보여줌 ✅ | 5 |

### 7-2. ❓ 미정 (공통규칙 7장, 정해지면 이 문서를 고침)

| 항목 | 영향받는 곳 |
|---|---|
| (MVP 이후) 이미 있는 회원 계정으로 로그인할 때 비회원 데이터 처리 | 1-1 |
| 개인정보 처리방침의 문의처 (팀 메일 등) | S-00-2 |
| 회피 성분 등록 방식 (데이터 담당과 결정) | S-01, S-03-1, 3-3 |
| ~~트랙 B(원료적 효능) 새 방식~~ ✅ 12-14 정함 (v3.0) | 3-3 `general_tags` 채움, 3-4 `general_overlap`은 `null` 그대로 |
| 향료 괄호 표기(`향료(리모넨…)`) 처리 | 3-3 `fragrance_status` |

---

## 8. 변경 이력

| 버전 | 날짜 | 내용 | 작성 |
|---|---|---|---|
| v5.5 | 2026-12-29 | 4-36 선택 피부 상태 정보 동의 조회·변경 API(`GET/PATCH /api/me/skin-consent`) 및 4-31·4-32 화장대 다 썼어요/복원 단축 경로(`/api/vanity/{product_id}/finish`, `/restore`) 호환 지원 추가 | M |
| v5.4 | 2026-12-29 | v2 D10 대체 상품(다른 제품 찾아보기) 탐색 API 추가: 4-35 `GET /api/products/{product_id}/alternatives` (카테고리·기능성·알레르겐·향료·가격 필터 및 다중 정렬 지원) | M |
| v5.3 | 2026-12-29 | v2 V6 뷰티 다이어리(아카이브) API 및 제품별 사용 기록 연계: 4-34 다이어리 CRUD API 및 선택 제품 최신 평가(`my_latest_usage_log`), 당일 평가 기록(`day_usage_logs`) 연동 명시 | M |
| v5.2 | 2026-12-29 | v2 V5 이브의 내 사용 기록 요약 기능 연동: 4-25 이브 챗봇 5번째 도구 `search_my_usage_logs`, 인텐트 `usage_log_summary`, 되묻기 액션 `pick_usage_log_product`, D7 원칙(메모 비전달) 명시 | M |
| v5.1 | 2026-12-29 | v2 V3 제품별 사용 기록 수정 API 추가: 4-33 수정(`PUT /api/products/{product_id}/usage-logs/{log_id}`) 및 v2 V4 제품 상세(4-2)·비교(4-11·4-18) `my_latest_usage_log` 연동 | M |
| v5.0 | 2026-12-29 | v2 V2 화장대 다 쓴 제품 기록 남기기 API 추가: 4-31 다 썼어요 전환(`POST /api/vanity/products/{product_id}/finish`), 4-32 복원(`POST /api/vanity/products/{product_id}/restore`), `user_vanity_product` is_finished·finished_at 스키마 반영 | M |
| v4.9 | 2026-12-29 | v2 V1 제품별 사용 기록 쌓기 API 추가: 4-28 등록(`POST /api/products/{product_id}/usage-logs`), 4-29 목록 조회(`GET /api/products/{product_id}/usage-logs`), 4-30 삭제(`DELETE /api/products/{product_id}/usage-logs/{log_id}`), 2-2 오류 `USAGE_LOG_NOT_FOUND`(404) | M |
| v4.8 | 2026-12-29 | H-12 반영: `POST /start` 폼 입력에 `skin_condition_agreed` (INTEGER 0/1, 선택) 추가, 1-1 및 사용자 테이블에 `skin_condition_agreed`·`skin_condition_agreed_at` 스키마 반영 | M |
| v4.7 | 2026-12-25 | PRD v6.0 맞춤: 루틴 `day`/`night`/`sub1`/`sub2`·한 단계 여러 제품(4-3·4-6·4-7), 화장대 제품 관리 폼(개봉일·유통기한·평점·메모·계절·보관, 4-3·4-20), 제품 등록 요청 4-27. 5장 화면설계서 v5.2 반영 | M |
| v4.6 | 2026-12-21 | 4-25 이브: 제품 화면 밖에서 비교를 물으면 기준 제품부터 화장대에서 고르게 함(`pick_compare_base` → `pick_compare`, 요청 `base_product_id`). 화장대 제품이 2개 미만이면 안내. "DB에 없는 제품·신제품" 질문은 보고 있는 제품으로 답하지 않고 `product_lookup_fail` + 검색 이동 버튼 | M |
| v4.5 | 2026-12-21 | 5장 S-00: `GET /?intro=1`이면 쿠키가 있어도 시작 화면(발표 시연용, 일반 `/`는 그대로 `/home`). `POST /start`는 이미 시작한 사용자면 새 비회원을 만들지 않고 쿠키도 바꾸지 않음(다시 동의해도 화장대 유지) | M |
| v4.4 | 2026-12-19 | 4-25 `mode: "live"`(Gemini 문장, 검사 통과)·`model`(쓴 Gemini 모델 이름, 아니면 null) 실제 값으로 채움. 검사 실패·시간 초과·사용량 초과·키 없음이면 `mode: "template"`. 키워드가 못 잡은 질문은 Gemini가 도구를 고르고 범위 밖이면 `intent: "out_of_scope"` 안내 | M |
| v4.3 | 2026-12-19 | 4-25 `actions[]`: 화면 이동(`type: "navigate"`)은 최대 1개, `key`는 `my_vanity`·`compare`·`routine_analysis`·`product_detail`·`ingredient_dictionary`·`search`만, `url`은 서버가 채움(프론트는 `url`을 그대로 씀). 비교 기록이 없으면 이동 버튼 없음. 고르기 버튼(`pick_*`)은 최대 8개. 원본 planning/10 §2.6 | M |
| v4.2 | 2026-12-19 | 4-25 이브 제품 성분 조회(Q3·Q4·일반 성분 질문): 요청 `target_product_id`, 응답 `must_say`(민감 질문에 꼭 들어간 안내 문장), 제품명 후보 되묻기 `actions[].type: "pick_product"`(최대 8개). DB에 없는 제품은 `answer_class: "cannot_confirm"`, `facts: {"found": false}` | M |
| v4.1 | 2026-12-19 | 4-25 이브 두 제품 비교: 요청 `compare_product_id` 추가. 비교 질문이면 먼저 `answer_class: "ask_back"`와 화장대 제품 버튼(`actions[].type: "pick_compare"`, `product_id`, 최대 8개)을 돌려주고, 고르면 사이트 비교와 같은 숫자(`shared_count` 등)로 답함. `CHATBOT_MODE=template`부터 | M |
| v4.0 | 2026-12-19 | 이브(EVE) 챗봇 API 추가: 4-25 `POST /api/eve/chat`(별칭 `/api/chat`), 4-26 `GET /api/health`, 2-2 오류 `CHATBOT_DISABLED`. 지금은 mock 모드만. 원본 계약은 planning/10 §5.2 | M |
| v3.9 | 2026-12-18 | HTML 비교 return_url 검증·전달, 제품 상세 compare_url/replacement_context, 개별 삭제·기준 승계, 다운로드 계약 및 전성분 강조 표시를 구현과 동기화. JSON API·저장 형식 유지 | M |
| v3.7 | 2026-12-16 | 검색 목적별 JSON 등록·부분 실패 처리·routine 파라미터·current_product·교체 선택 템플릿 값 및 화면 구현 현황 보충 | M |
| v3.6 | 2026-12-16 | 3-4에 "결과 화면에만 쓰는 값" 추가 (전성분·확인 상태·보고번호·태그별 묶음), 6장 결과 화면 순서를 새 표에 맞춤. JSON API 응답 모양·판정 규칙은 그대로 | M |
| v3.5 | 2026-12-15 | H-10·J-9: 3-1 ProductSummary에 `clean_name` 추가, 4-1 검색·4-2 상세 및 공통 제품 응답에 전달. 예전 기록은 null. 데이터 버전 2026-12-15.1 | M |
| v3.4 | 2026-12-14 | **3-3 `general_tags[].evidences` 추가 (태그 B 근거를 MVP 화면에, M 결정, planning/06 v0.4)**: 성분마다 `{raw_ingredient_name, evidence_summary}`, `verified`만, `ingredient_names`와 같은 순서. 화면 문구 1줄(펼쳐서 "연구 요약", 안내 문장). 기존 필드는 그대로. 비교 표·루틴 분석 #3도 같은 값. 서버·테스트 있음, 화면은 H (M-20) | M |
| v3.3 | 2026-12-14 | **기능성 고시 성분을 데이터 기준으로**: 3-3 `is_functional_ingredient`, 3-4 `functional_overlap.ingredients`, 3-5 성분 카드가 쓰는 목록을 손으로 적은 11개에서 식약처 기능성 데이터의 주성분(`active_ingredient`) 기준으로 바꿈 (공통규칙 2.5, seed 기준 28개, 자외선 차단 성분 등 15개가 빠져 있었음). 값 이름·모양은 그대로. 3-4의 잘못된 참조(공통규칙 1.5 → 2.5) 고침. 루틴 분석 `rule_version` 0.2.0 → **0.3.0**. 서버·테스트 있음, 화면 코드는 바꿀 것 없음 (화면설계서 문구는 H, M-21) | M |
| v3.2 | 2026-12-14 | **5-2 홈 검색에서 성분도 찾기 (S9)**: 검색 화면 `explore`일 때 `ingredient_items`(최대 4개)·`ingredient_total`·`ingredient_search_url`. **4-23 흔한 이름 짝 목록**(예: 히알루론산 → 하이알루로)·**자동 바꿈 규칙**(표기 18가지, "○○산" → "○○애씨드", "○○유" → "○○오일")·띄어쓰기·붙임표 무시. 짝 목록은 `common_names.csv`(성분마다 한 줄, 흔한 이름 있는 성분 260개, AI 후보·자동 검증, 사람 확인 전). **5-2 홈 검색 제품 결과에 검색한 성분이 든 제품도**(`matched_ingredient`). 서버·테스트 있음, 화면은 H (M-19 3-1) | M |
| v3.1 | 2026-12-14 | **3-3 기능성 태그에 `mfds_report_nos`·`spf`·`pa` (J-2 ⑦, MVP에 넣기로 M 결정)**: 식약처 번호 목록, 자외선 차단 줄의 SPF·PA 원본 그대로. 화면 문구 1줄 ("인증"으로 쓰지 않음). 서버·테스트 있음, 화면은 H | M |
| v3.0 | 2026-12-14 | **3-3 `general_tags` 채움 (태그 B, MVP M11, planning/06 v0.3)**: `verified`만, 태그별 전성분 원문 이름·원문 순서, 없으면 `[]`, 전성분 없으면 `null`. 화면 문구 3줄. 3-4 `general_overlap`은 루틴 분석에서 세지 않아 `null` 그대로. 서버·테스트 있음, 화면은 H (M-20) | M |
| v2.9 | 2026-12-14 | **Should S9 성분 조회 (H-8, MVP 범위 v1.5)**: 3-5 `IngredientSummary`, 4-23 `GET /api/ingredients`, 4-24 `GET /api/ingredients/{id}`, 오류 `INGREDIENT_NOT_FOUND`, 화면 주소 `/ingredients`·`/ingredients/{id}`, 홈 `featured_ingredients`. 이미 있는 데이터만 씀(EWG 등급·배합 목적·CAS 번호 없음). 서버·테스트 있음, 템플릿은 H | M |
| v2.8 | 2026-12-13 | 5-3 구현 현황: 기능성 중복·루틴 분석 #2·#3 "미구현" → 구현(서버), 화면은 H M-16·M-17. 테스트 167개 | M |
| v2.7 | 2026-12-13 | 4-9 루틴 분석 #2·#3·교체할 제품 고르기를 **Should(S2) → Must(M10)** (MVP 범위 v1.0). 4장 목록·5장 화면 주소 표 범위 표시 | M |
| v2.6 | 2026-12-13 | **4-9 루틴 분석 #2·#3 서버 만듦**: `POST /api/analysis/replace`(#1·#2·#3 한 번에 저장, 실제 루틴은 그대로), 화면 주소 `GET /replace`(둘 다 고르면 검색으로)·`POST /analysis/replace`(결과로 이동). 저장 칸·내 기록 제목(`before_product`·`after_product`). 화면은 H | M |
| v2.5 | 2026-12-13 | **3-4 루틴 분석 판정 기준 바꿈 (결정표 J1, H·J·M 결정, planning/05):** `overlap_found` = 같은 기능성 태그(검토 끝난 줄만)·고시 성분 11개가 2개 이상 제품에, `partial` = 뺀 제품이 있을 때만(성분 미연결은 `missing`만), `functional_overlap`에 `items`(태그)·`ingredients`(고시 성분·원문 이름) 실제 값, 공통 성분은 판정에 안 씀. 6장 결과 문구·화면 순서. 규칙 버전 0.2.0 | M |
| v2.4 | 2026-12-13 | 3-3 `oil_ingredients` 추가 (J-6): 오일류 4줄(오일/유지·에센셜 오일·실리콘·가용화제), 원문 이름·원문 순서, 전성분 없으면 `null`. 화면 문구 3줄. 공통규칙 7장 "오일류 데이터 모양" 닫음. 제품 상세·제품 간 비교·루틴 분석 #3 모두 ProductFacts라 같이 들어감 | M |
| v2.3 | 2026-12-13 | 루틴 분석 #3(`pair_comparison`)에도 `shared_ingredient_ids` 추가: 제품 간 비교와 보여 주는 항목이 같으므로 🟡 색칠도 같게. #3은 Should(S2)라 서버는 아직 없음, 만들 때 4-11과 같은 함수를 씀 | M |
| v2.2 | 2026-12-13 | 이름 규칙 (M 결정, 공통규칙 4.3): "통합 분석"은 하단 탭 이름, 그 안의 기능은 "루틴 분석 #1·#2·#3"과 "제품 간 비교". 본문의 기능 이름을 바꿈. 주소·필드·스키마 이름(`/analysis`, `IntegratedResult` 등)은 그대로 | M |
| v2.1 | 2026-12-13 | H-6 반영: 화면 주소 `GET /home`(S-00-H)·`GET /products/{product_id}`(S-01-2)·검색 `purpose=explore` 추가, 재방문 `/`·`POST /start` 이동을 `/home`으로(프로필 저장 후는 `/vanity` 그대로), 로그인 `return_to` 기본값 `/home`. 5-2에 홈·제품 상세 넘기는 값, 5-3 하단 탭. H-3 남은 것: `POST /start` 줄의 옛 `/profile` 이동 고침 5장 S-00 `GET /` 설명을 2단계 온보딩(로그인 화면 → STEP 1 기능 소개 → STEP 2 이용 동의)으로 맞춤(H-3). 3-3 `ingredient_names` 빈칸이면 `[]`·태그만, 그때 `is_estimated`는 `false`(J-5). | M |
| v2.0 | 2026-12-13 | 제품 간 비교 표(카드 7) 기획 반영: 3-3 `fragrance_status`를 표준 성분 23번 기준으로(결정표 J4 c), `fragrance_names`(원문 이름)·`ingredients[].is_functional_ingredient`(고시 성분 11개) 추가, 오일류는 필드 없이 "준비 중", 함량은 원문 그대로. 4-11 `shared_ingredient_ids` 추가. 화면 문구에 향료 원문 이름·전성분 색칠 범례. 통합 분석(3-4)은 결정표 J1 팀 확인 후 반영 | M |
| v1.9 | 2026-12-12 | 회원·비회원 피부 프로필 정책 승인 반영: 온보딩 약관 동의 후 화장대(`/vanity`) 직행, 피부 프로필 API(4-12~4-14) 회원 전용(`403 MEMBER_ONLY`) 지정, 비회원 `/profile` 접근 시 로그인 안내(`GET /auth/login-guide`) 리다이렉트, In-place Upgrade 데이터 보존 설계 명시 | H |
| v1.8 | 2026-12-11 | HTML 검색에서 루틴 없이 화장대에 바로 추가, 보유 전체 owned_groups에서 루틴 관리. GET 추가는 호환용 확인, JSON API 계약 유지 | M 대행(H 담당 업무) |
| v1.7 | 2026-12-11 | 글자 입력 즉시 검색·한글 조합 완료 처리, 화면 문구 간결화(화면설계서 v3.2). API·DB 계약 동일 | M 대행(H 담당 업무) |
| v1.6 | 2026-12-11 | 화면설계서 v3.1 정합성 점검: 모바일 제목 한 줄·화면 연결/검수 상태 보완, 서버 계약 변경 없음 | M 대행(H 담당 업무) |
| v1.5 | 2026-12-11 | 사용자 정정: 검색 모달 대신 카테고리 내장 검색창·상품 드롭다운, 안내/선택 완료 버튼 제거. 기존 GET·AJAX·선택 보존 유지(화면설계서 v3.0) | M 대행(H 담당 업무) |
| v1.4 | 2026-12-11 | 화면설계서 v2.9 동기화: 검색 모달·닫기/뒤로가기·검색 결과 부분 갱신, 모바일 심볼/내 정보 상단. 서버·API·DB 계약은 동일 | M 대행(H 담당 업무) |
| v1.3 | 2026-12-11 | 화면설계서 v2.8 동기화: PC 상단 탭·모바일 탭, 검색 후 결과 표시, 검증된 return_to·비교 선택 보존·정보 삭제 취소 경로. JSON API 계약 유지 | M 대행(H 담당 업무) |
| v1.2 | 2026-12-11 | 사용자 요청으로 화면설계서 v2.7 동기화: 4개 탭, `/analysis`·`/me`, 내 프로필 분리, 결과 템플릿 `result`·메뉴 `profile` 전달값, 분석·비교 구현/미구현 연결 현황 기록. 개인정보 처리방침 표의 누락 열·중복 행 및 인증 예외 정리 | H |
| v1.1 | 2026-12-11 | 4-3~4-7·4-20 화장대·루틴과 화면 주소 구현. 루틴 넣기·빼기·삭제 후 `/vanity?routine=<루틴>`으로 돌아감(메인이면 `/vanity`) 🔶, 5-2에 화장대·넣을 루틴 고르기 화면에 넘기는 값 🔶 | M |
| v1.1 | 2026-12-11 | 4-1·4-2·`GET /search` 구현. 4-1 검색어는 띄어쓰기로 나눈 낱말이 모두 제품명·브랜드에 있어야 찾음, 정렬은 브랜드·제품명 순. 5-2에 검색 화면에 넘기는 값 🔶 | M |
| v1.1 | 2026-12-11 | `GET /privacy` 구현 (동의 전에도 열림). 5-2에 처리방침에 넘기는 값 🔶, 문의처는 `config.py`의 `PRIVACY_CONTACT` 한 줄 (❓ 미정) | M |
| v1.1 | 2026-12-11 | 4-22 `DELETE /api/me`와 `POST /me/delete` 구현 (확인 화면 → 지우고 쿠키 삭제 → `/`). 5-2에 확인 화면에 넘기는 값 🔶 추가 | M |
| v1.1 | 2026-12-11 | 4-12~4-15 프로필 API와 `GET·POST /profile`, `POST /profile/reset` 구현. 5-1 아래에 화면에서 보통 막히는 경우의 문구 🔶 추가, 4-13 오류 `message` 규칙 | M |
| v1.1 | 2026-12-11 | 1-1 비회원 쿠키 정함(`ba_guest`, 1년, HttpOnly, SameSite=Lax, DB에는 SHA-256 값만 저장), 개발용 1번 사용자 임시 규칙 없앰. `POST /start`·`GET /` 구현 | M |
| v1.1 | 2026-12-11 | 5-2 템플릿에 넘기는 값 추가 (주 API 응답은 펼침, 다른 API는 이름 붙임, `errors`), 개발용 미리보기 연결 | M |
| v1.1 | 2026-12-11 | 6장 화면별 상세 동작을 화면설계서 8장으로 옮기고 안내만 남김 (결과 문구 표는 그대로). 화면 인벤토리 → 화면설계서로 이름 바꿈 | M |
| **v1.1** | 2026-12-10 | **정책 동의 문구 확정 반영 (화면 인벤토리 v1.3):** `POST /start`에 `age_confirmed`(만 14세 이상) 추가, 4-13 피부 고민 따로 동의(`skin_concerns_agreed`), 4-22 `DELETE /api/me` 내 정보 전체 지우기와 화면 주소 `POST /me/delete`, S-00-2 `GET /privacy` 처리방침, 보관 기간은 "지울 때까지"(자동 삭제 없음). 7-2 정책 동의 문구 행을 문의처 행으로 바꿈 | M |
| v1.0 | 2026-12-10 | **확정.** 결정표 A·B·C·F·G·H를 모두 반영하고 남은 🔶 제안 표시를 모두 지움 (H1 비회원 쿠키 삭제, H2 "기타" 입력 저장 조건, H3 공통 오류 화면). 이후 바꿀 때는 결정표에 올리고 버전을 올림 | M |
| v0.8 | 2026-12-10 | (추가) 결정표 G3·G4 OK → G 모두 정함, 정해진 항목의 🔶 표시 삭제, 남은 작은 제안 H1~H3 정리 | M |
| v0.8 | 2026-12-10 | (추가) 결정표 G1 OK, G2: 4-21 기록 삭제와 화면 주소 `POST /history/{kind}/{id}/delete` 추가, 내 기록 50개 확정 | M |
| v0.8 | 2026-12-10 | **결정표 F 반영 (화면 인벤토리 v1.2):** 4-4 추가할 때 루틴 고르기(`routine_types`, `replace`), 4-6 자리에 제품이 있으면 바꿀지 물어보기(`replace`, 오류 `details`), 4-20 여러 개 골라 삭제, 삭제·바꾸기 확인 화면(`confirm.html`), 4-11 비교 표를 `POST`로 만들고 저장, 4-18 저장된 비교 기록, 4-19 내 기록(S-04, Should 🔶), 오류 `COMPARISON_NOT_FOUND`, 화면 주소 `GET /vanity/add`·`POST /vanity/delete`·`POST /compare`·`GET /compare/{id}`·`GET /history`. 7-1 정리, G 제안 4개 | M |
| v0.7 | 2026-12-10 | (추가) 소셜 로그인 제공자 카카오 확정(구글·네이버는 MVP 이후), 기존 회원 계정 처리는 MVP 이후 | M |
| v0.7 | 2026-12-10 | (추가) 결정표 B-2: 로그인 폴더 `auth/`, 비회원 데이터 회원 이전 확정. 제공자는 무료 조건으로 미정 | M |
| v0.7 | 2026-12-10 | **화면 인벤토리 v1.0 반영:** 메인 = 내 화장대(`/home` 삭제), 정책 동의·`POST /start`·`NO_USER`, 루틴 API(4-6·4-7)와 오류 코드 3개, 화장대 응답을 루틴 3개 + 그 외 보유 제품으로, 통합 분석(4-8 #1, 4-9 #1·#2·#3, `IntegratedResult`·`OverlapReport`), 제품 간 비교 표(4-11, `ProductFacts`, 기준 포함 최대 3개, 향료·원료적 효능 "준비 중"), 새 제품 상세·비교 대상 고르기 화면 삭제, 프로필 필수 항목·닉네임·민감도 도움말, `comparison_scope` 삭제, `vanity_empty`→`routine_empty`. 결정표 B-1 해결 | M |
| v0.6 | 2026-12-10 | 데이터 담당 회신 반영: 4-2에 `functional_check_status`·`functional_checked_at`·`allergens`와 화면 문구, 4-12 `registration_status` 코드·`active_ingredient`·`is_estimated`, 4-13 `source_type` 코드, 7-2 해결 2건 삭제 | M |
| v0.5 | 2026-12-10 | 7-1 제안 10개(결정표 A) 확정: 🔶 표시 삭제, 코드값·필드는 공통규칙 1.5·부록 B로 옮김 | M |
| v0.4 | 2026-12-10 | 분석 결과 저장 방식: 실행(POST) → 결과 주소(`GET /analysis/{id}`)로 이동, 4-14 결과 조회 API·`ANALYSIS_NOT_FOUND` 추가, 본인만 열람 | M |
| v0.3 | 2026-12-10 | 필드 이름을 부록 B에 맞춤(`ingredient_order`, `functional_category_id`, `ingredients_raw` 🔶 표시), 5-1 폼 입력칸 이름 추가, 피부 고민·로그인·메인 폴더·미등록 제품 결정 반영 | M |
| v0.2 | 2026-12-10 | 직접 고르기 비교를 Must로(화장대 밖 제품 포함, 검색 화면 재사용), 화면 담당 폴더를 공통규칙 3.1에 맞춤, 민감도 3단계 반영 | M |
| v0.1 | 2026-12-10 | 초안 작성 | M |
