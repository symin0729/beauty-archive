# 2026-12-22 최종 발표 이후 변경 내역 보고서 (Post-Presentation Updates)

> **문서 기준일**: 2026년 12월 30일  
> **조사 대상 기간**: 2026-12-22 00:00 KST (최종 발표 및 v1 MVP 동결 기준 커밋 `4b3209e`) ~ 2026-12-30 현재  
> **대상 브랜치**: `main`, `develop`, `feature/work_H`, `feature/work_M`  
> **문서 목적**: 12/22 최종 발표 이후 진행된 실사용성 개선, 법적 규제 준수(개인정보보호법 기반 피부 정보 선택 동의 분리), 아카이브/다이어리 UI/UX 고도화, 그리고 v2 MVP(사용 기록 누적, 다 쓴 제품 관리, AI 챗봇 이브 연동, N+1 쿼리 최적화 등)의 실제 변경 내역을 사실(Fact) 기반으로 종합 정리

---

## 1. 요약 (12/22 최종 발표 이후 변화 한눈에 보기)

12/22 최종 발표(v1 MVP 완료) 이후, 프로젝트는 **① UI/UX 실사용성 고도화 및 네비게이션 구조 안정화**, **② 개인정보보호법 준수를 위한 온보딩 피부 정보 선택 동의 체계 분리**, **③ 아카이브 탭 및 뷰티 다이어리(스킨 노트) 풀스택 구현**, **④ v2 MVP 핵심 기능(제품별 사용 기록 누적, 다 쓴 제품 관리, 이브 챗봇 사용 기록 요약, 대체 상품 탐색, N+1 쿼리 최적화)**을 집중적으로 구현하고 main 브랜치 배포까지 완료했습니다.

### 12/22 이후 변경 내역 요약표

| 날짜 (KST) | 구분 | PR / 커밋 | 작업자 | 핵심 변경 내용 | 테스트 / 상태 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **12-29 20:55** | 프론트/문서 | `d7431fb`<br>`fcb8707` | H (Joon Hyoung Lee) | • H-12 온보딩 선택 피부 동의 UI 작업 완료 정리 (`H_프론트엔드.md`)<br>• develop 최신 변경사항을 `feature/work_H`로 머지 및 동기화 | 로컬 검증 완료 |
| **12-29 19:59** | 릴리즈 | **PR #179** | M (Minwoo Sung) | • **release: v2 MVP 백엔드 전 기능 구현, 스키마 마이그레이션 및 쿼리 최적화** (develop → main 머지) | CI 통과 (766 passed) |
| **12-29 19:46** | 백엔드/협업 | `71d699c` | M (Minwoo Sung) | • `docs/team/M_백엔드.md`에 H 프론트엔드 연동 요청(M-33) 발행 (v2 V1~V6, D5, D10 연동 가이드 전달) | 문서 반영 완료 |
| **12-29 19:38** | 백엔드/DB/성능 | **PR #178** | M (Minwoo Sung) | • 배포 DB(Supabase) 스키마 마이그레이션 점검/보강<br>• 선택 피부 정보 동의 API(`GET/PATCH /api/me/skin-consent`, 4-36) 구현<br>• 화장대 단축 경로(`/api/vanity/{product_id}/finish`, `/restore`) 추가<br>• DB 인덱스 3종 추가 및 다이어리 히스토리 N+1 쿼리 배치 패칭 최적화 | 766 passed, 3 skipped |
| **12-29 16:55** | 백엔드/기능 | **PR #177** | M (Minwoo Sung) | • v2 V6 다이어리-사용 기록 연계(SelectedProductInfo `my_latest_usage_log`, `day_usage_logs`, 4-34)<br>• v2 D5 화장대 평점/메모를 사용 기록으로 일회성 이관(`data/scripts/migrate_vanity_logs.py`)<br>• v2 D10 대체 상품 탐색 API(`GET /api/products/{id}/alternatives`, 4-35) 구현 | 764 passed |
| **12-29 15:44** | 백엔드/AI | **PR #176** | M (Minwoo Sung) | • v2 V5 이브의 내 사용 기록 요약 기능 구현<br>• 챗봇 도구 `search_my_usage_logs` 추가, 인텐트 `usage_log_summary` 라우팅, 되묻기 액션 `pick_usage_log_product`<br>• 프라이버시 원칙: D7 사용 기록 메모 본문은 LLM 프롬프트에 미전달 | 751 passed |
| **12-29 15:06** | 백엔드/기능 | **PR #175** | M (Minwoo Sung) | • v2 V3 사용 기록 수정 API(`PUT /api/products/{id}/usage-logs/{log_id}`, 4-33)<br>• v2 V4 살 때 보여주기: 제품 상세/비교 화면 응답 내 `my_latest_usage_log` 연동 | 744 passed |
| **12-29 14:48** | 백엔드/DB/기능 | **PR #174** | M (Minwoo Sung) | • v2 V2 다 쓴 제품 기록 남기기("다 썼어요" 상태 관리)<br>• `user_vanity_product` 테이블에 `is_finished`, `finished_at` 컬럼 추가<br>• `POST /api/vanity/finish`, `POST /api/vanity/restore`, `GET /api/vanity` finished_items 분리 | 737 passed |
| **12-29 11:52** | 백엔드/DB/기능 | **PR #173** | M (Minwoo Sung) | • v2 V1 제품별 사용 기록 누적 API(4-28~4-30: POST/GET/DELETE `/api/products/{id}/usage-logs`) 구현<br>• `product_usage_log` 테이블 신규 스키마 구축 (평점, 개봉일, 사용기간, 메모, 재구매 의향, 피부 반응 태그) | 731 passed |
| **12-29 11:29** | 기획/문서 | **PR #172** | M (Minwoo Sung) | • H-12 온보딩 선택 피부 상태 동의 정책 문서 동기화 (`docs/planning/04_policy-and-edge-cases.md`, API 명세서 v4.8, `backend/common/rules.md`) | 문서 검증 완료 |
| **12-29 11:04** | 프론트/법적규제 | **PR #171** | H (Joon Hyoung Lee) | • **온보딩 약관 동의 UI 시안(SVG) 개선 및 `[선택] 피부 상태 정보 수집·이용 동의` 신설**<br>• `app_user.skin_condition_agreed` 컬럼 추가 및 미동의 사용자 피부정보 격리 로직<br>• 온보딩 플로우 내 피부 고민 설문 건너뛰기 처리<br>• `frontend/docs/온보딩_선택피부정보동의UI구현_v1.0.md` 작성 | 722 passed |
| **12-28 17:16** | 프론트/DB | **PR #170** | H (Joon Hyoung Lee) | • **아카이브 뷰티 다이어리 UI/UX 고도화 및 `/api/diary` 실연동**<br>• PostgreSQL `daily_skin_notes` 시퀀스 권한 및 boolean 기본값 버그 수정<br>• 다이어리 스킨 노트 작성/조회 통합 테스트 13종 추가 | 722 passed |
| **12-28 16:51** | 브랜치 동기화 | **PR #169** | M (Minwoo Sung) | • sync: merge develop into main (v2 MVP 범위 정의 및 아카이브 탭 기반 main 반영) | 충돌 해결 완료 |
| **12-28 16:40** | 브랜치 동기화 | **PR #168** | M (Minwoo Sung) | • sync: merge main into develop (PR #165 및 #166 머지 이후 브랜치 충돌 해결) | 머지 완료 |
| **12-28 16:35** | 기획/문서 | **PR #167** | M (Minwoo Sung) | • v2 MVP 기능 범위 초안 문서(`docs/planning/12_v2-mvp-scope.md`) 추가 (사용 기록 누적 V1~V5 정의)<br>• H 작업(아카이브 탭) develop 브랜치로 머지 | 검토 완료 |
| **12-27 22:15** | 프론트/UI | **PR #165** | H (Joon Hyoung Lee) | • **전성분 요약 바텀시트 UI 컴포넌트 신설 및 전성분 분석 연계**<br>• **뷰티 다이어리 스킨 노트 작성 UI 모달 구현**<br>• **하단 글로벌 네비게이션 5탭 체제 확립 (홈, 탐색, 아카이브, 분석, 마이)**<br>• 아카이브 탭 분리에 따른 네비게이션 E2E/단위 테스트 전면 최신화 | 709 passed |
| **12-27 11:23** | 기획/문서/에셋 | **PR #166** | M (Minwoo Sung) | • PRD v6.0 반영 및 산출물 문서 번호 체계 재정비 (`planning/09~11`, `reports/05~08`, 구문서 `archive/` 격리)<br>• 미사용 프레젠테이션 슬라이드/에셋 대규모 삭제 (저장소 다이어트) | doc-links 검증 완료 |

---

## 2. 머지된 PR / 커밋별 상세 내역 (최신순)

### 2.1. PR #179: release: v2 MVP 백엔드 전 기능 구현, 스키마 마이그레이션 및 쿼리 최적화
- **머지 일시**: 2026-12-29 19:59 KST
- **작성자 / 머지자**: M (`symin0729` / Minwoo Sung)
- **대상 브랜치**: `develop` → `main`
- **핵심 내용**:
  - v2 MVP 기획(`docs/planning/12_v2-mvp-scope.md`)에 따른 백엔드 10대 과제(V1~V6, D5, D10, 개인정보 선택 동의 4-36, Supabase 마이그레이션 및 N+1 쿼리 최적화)가 모두 완료되어 프로덕션 브랜치인 `main`에 최종 통합 릴리즈되었습니다.
- **검증 상태**: GitHub Actions CI 통과 (766 passed, 3 skipped, 1 warning).

---

### 2.2. PR #178: fix: 배포 DB 스키마 마이그레이션 보강, 온보딩 선택 피부 동의 API 연동, 성능 최적화
- **머지 일시**: 2026-12-29 19:38 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `backend/features/profile/router.py`: `GET/PATCH /api/me/skin-consent` 엔드포인트 구현
  - `backend/features/vanity/router.py`: 단축 경로 `POST /api/vanity/{product_id}/finish`, `/restore` 지원
  - `backend/features/diary/service.py`: N+1 쿼리 배치 패칭 함수 `_populate_diary_records_batch` 구현
  - `data/scripts/postgres_db.py`: Supabase PostgreSQL 마이그레이션 SQL 및 복합 인덱스 생성 로직 보강
  - `backend/common/schema.sql` / `backend/common/schema_postgres.sql`: 스키마 동기화
  - `docs/02_api-spec.md`: API 명세서 v5.5 갱신
  - `tests/features/profile/test_privacy.py`, `tests/features/diary/test_diary_performance.py`: 테스트 추가
- **사용자 관점 변화**:
  - 마이페이지/설정에서 사용자가 언제든지 '피부 상태 정보 수집·이용 동의' 상태를 조회하고 철회 또는 재동의할 수 있습니다.
  - 화장대에서 특정 제품을 "다 썼어요" 처리하거나 다시 화장대로 복원할 때 더 빠르고 직관적인 단일 클릭 액션이 지원됩니다.
  - 뷰티 다이어리 월간/기간 히스토리 조회 시 로딩 속도가 비약적으로 향상되었습니다.
- **기술적 / 백엔드 변화**:
  - **4-36 API 추가**: `GET /api/me/skin-consent` (현재 동의 여부 및 동의/철회 일시 조회), `PATCH /api/me/skin-consent` (동의/철회 토글 및 철회 시 저장된 피부 고민 격리).
  - **N+1 쿼리 해결**: 기존 다이어리 날짜별 기록 조회 시 루프 내에서 개별 쿼리하던 `diary_product_usages`, `daily_skin_notes`, `product_usage_logs`를 `IN (...)` 단일 쿼리로 배치 로드하는 `_populate_diary_records_batch`로 리팩터링.
  - **DB 복합 인덱스 3종 신설**:
    - `idx_usage_logs_user_product` ON `product_usage_log(user_id, product_id)`
    - `idx_usage_logs_user_date` ON `product_usage_log(user_id, created_at)`
    - `idx_vanity_user_finished` ON `user_vanity_product(user_id, is_finished)`
  - **Supabase 마이그레이션 보강**: 배포 환경(Supabase PostgreSQL)에 컬럼 누락(`skin_condition_agreed`, `is_finished`, `finished_at`)이 발생하지 않도록 `data/scripts/postgres_db.py`에 안전한 DDL 마이그레이션 구문 반영.
- **테스트 결과**: 766 passed, 3 skipped, 1 warning (111.45s).

---

### 2.3. PR #177: feat: v2 MVP V6 다이어리-사용 기록 연계, D5 화장대 평점/메모 이관, D10 대체 상품 탐색 API
- **머지 일시**: 2026-12-29 16:55 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `backend/features/diary/router.py`, `service.py`: SelectedProductInfo에 `my_latest_usage_log` 포함, `GET /api/diary/{date}/usage-logs` (4-34) 구현
  - `backend/features/products/router.py`, `service.py`: `GET /api/products/{id}/alternatives` (4-35) 구현
  - `data/scripts/migrate_vanity_logs.py`: 화장대 평점/메모를 `product_usage_log`로 1:1 이관하는 배치 스크립트 작성
  - `docs/02_api-spec.md`: API 명세서 v5.3 및 v5.4 반영
  - `tests/features/products/test_product_alternatives.py`, `tests/features/products/test_migrate_vanity_logs.py`, `tests/test_diary_usage_integration.py`: 테스트 추가
- **사용자 관점 변화**:
  - 뷰티 다이어리에서 특정 날짜에 사용한 제품을 확인할 때, 그 제품에 대해 남겼던 최근 사용 기록(별점, 개봉일, 메모 등)이 함께 표시됩니다.
  - 마음에 들지 않거나 다 쓴 제품의 상세 화면에서 "이 제품의 대체 상품 찾기"를 누르면, 동일 카테고리 내에서 위험 성분이 적고 내 피부 타입에 더 적합한 추천 대체 상품 목록을 확인할 수 있습니다.
- **기술적 / 백엔드 변화**:
  - **4-34 API**: `GET /api/diary/{date}/usage-logs`를 통해 특정 날짜에 작성된 제품별 사용 기록 조회.
  - **4-35 API**: `GET /api/products/{id}/alternatives?limit=5` 엔드포인트 신설. 원본 제품과 동일 카테고리 제품 중 알레르기 유발 성분 및 주의 성분이 적고, 평점 및 브랜드 신뢰도가 높은 상위 5개 대체 후보를 스코어링하여 반환.
  - **D5 데이터 이관**: 기존 `user_vanity_product`의 `user_rating`, `user_memo` 컬럼 데이터를 신규 다회 사용 기록 테이블(`product_usage_log`)로 마이그레이션하는 멱등성 스크립트(`migrate_vanity_logs.py`) 완성.
- **테스트 결과**: 764 passed.

---

### 2.4. PR #176: feat: v2 MVP V5 이브의 내 사용 기록 요약 기능 구현
- **머지 일시**: 2026-12-29 15:44 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `backend/features/chatbot/tools.py`: `search_my_usage_logs` 도구 함수 구현
  - `backend/features/chatbot/service.py`: 챗봇 오케스트레이터 및 프롬프트 연동, 인텐트 라우팅
  - `backend/features/chatbot/intent_classifier.py`: `usage_log_summary` 인텐트 추가
  - `docs/02_api-spec.md`: API 명세서 v5.2 반영
  - `tests/features/chatbot/test_chatbot_usage_logs.py`: 7개 테스트 케이스 추가
- **사용자 관점 변화**:
  - AI 챗봇 이브(Eve)에게 "내가 이 수분크림 언제부터 썼지?", "지난번에 쓴 세럼 어땠어?"라고 물어보면, 사용자가 과거에 기록한 별점, 개봉일, 사용 기간, 재구매 의향을 바탕으로 친절하고 명확하게 요약해 줍니다.
  - 기록된 제품이 여러 개이거나 모호할 경우, 이브가 "어떤 제품의 사용 기록을 확인해 드릴까요?"라며 되묻기 선택지 버튼을 제시합니다.
- **기술적 / AI 프라이버시 설계 변화**:
  - **도구 정의**: `search_my_usage_logs(product_name, limit)` 도구를 이브의 Function Calling 목록에 등록.
  - **D7 프라이버시 원칙 엄격 준수**: 사용자의 자유 텍스트 메모(`memo`)는 사적인 민감 정보일 수 있으므로 **LLM 시스템 프롬프트/컨텍스트에 원문을 전달하지 않고**, 사용 일자, 별점(`rating`), 재구매 의향(`repurchase_intention`), 피부 반응 태그(`skin_reactions`)만 정형화하여 전달하도록 설계.
- **테스트 결과**: 751 passed.

---

### 2.5. PR #175: feat: v2 MVP V3 사용 기록 수정 API 구현, V4 살 때 보여주기 연동
- **머지 일시**: 2026-12-29 15:06 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `backend/features/products/router.py`, `service.py`: `PUT /api/products/{id}/usage-logs/{log_id}` (4-33) 구현
  - `backend/features/products/service.py`: `get_product_detail` 및 `compare_products` 응답 스키마에 `my_latest_usage_log` 필드 연동
  - `docs/02_api-spec.md`: API 명세서 v5.1 반영
  - `tests/features/products/test_product_usage_logs.py`: 수정 및 상세/비교 연동 테스트 추가
- **사용자 관점 변화**:
  - 이전에 작성한 제품 사용 기록의 평점, 개봉일, 메모, 재구매 의향, 피부 반응 태그를 언제든 수정할 수 있습니다.
  - 새로운 제품을 사기 위해 제품 상세 화면을 보거나 다른 제품과 1:1 비교를 할 때, "내가 예전에 이 제품을 썼을 때 어땠는지"(`my_latest_usage_log`)가 상단에 바로 표시되어 재구매 및 구매 결정에 직접적인 도움을 줍니다.
- **기술적 / 백엔드 변화**:
  - **4-33 API**: 작성자 본인 인증(`user_id` 검증) 후 기존 사용 기록 레코드를 부분 또는 전체 업데이트하는 `PUT` 엔드포인트 제공.
  - **V4 상세/비교 연동**: `GET /api/products/{id}` 및 `POST /api/products/compare` 호출 시 요청자 토큰이 유효한 경우 해당 사용자의 최근 사용 기록 1건을 결합하여 반환.
- **테스트 결과**: 744 passed.

---

### 2.6. PR #174: feat: v2 MVP V2 다 쓴 제품 기록 남기기 ("다 썼어요" 상태 관리)
- **머지 일시**: 2026-12-29 14:48 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `backend/common/schema.sql` / `schema_postgres.sql`: `user_vanity_product`에 `is_finished` (BOOLEAN DEFAULT 0), `finished_at` (TIMESTAMP) 컬럼 추가
  - `backend/features/vanity/router.py`, `service.py`: 완료 처리 및 복원 엔드포인트 추가, `GET /api/vanity` 응답 분리
  - `docs/02_api-spec.md`: API 명세서 v5.0 반영
  - `tests/features/vanity/test_vanity_finished.py`: 7개 테스트 케이스 추가
- **사용자 관점 변화**:
  - 화장대에 등록된 화장품을 다 썼을 때 삭제하지 않고 "다 썼어요" 버튼을 눌러 **'다 쓴 제품(공병)'** 보관함으로 이동시킬 수 있습니다.
  - 실수로 완료 처리한 경우 언제든지 "화장대로 복원"할 수 있습니다.
  - 화장대 화면에서 [사용 중인 제품]과 [다 쓴 제품]을 탭으로 분리하여 깔끔하게 관리할 수 있습니다.
- **기술적 / 백엔드 변화**:
  - `user_vanity_product` 테이블의 소프트 상태 관리(`is_finished`, `finished_at`).
  - **4-31 API**: `POST /api/vanity/finish` (제품 ID를 전달받아 다 쓴 제품으로 전환하고 완료 일시 기록).
  - **4-32 API**: `POST /api/vanity/restore` (다 쓴 제품을 다시 사용 중인 화장대로 복원).
  - `GET /api/vanity`: 기존 `items` 외에 `finished_items` 필드를 추가로 응답하거나 쿼리 파라미터(`include_finished=true`)로 분리 제공.
- **테스트 결과**: 737 passed.

---

### 2.7. PR #173: feat: v2 MVP V1 제품별 사용 기록 누적 API 구현
- **머지 일시**: 2026-12-29 11:52 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `backend/common/schema.sql` / `schema_postgres.sql`: `product_usage_log` 테이블 DDL 추가
  - `backend/features/products/router.py`, `service.py`: 사용 기록 생성/조회/삭제 엔드포인트 구현
  - `docs/02_api-spec.md`: API 명세서 v4.9 반영
  - `tests/features/products/test_product_usage_logs.py`: 신규 테스트 작성
- **사용자 관점 변화**:
  - 하나의 제품에 대해 한 번의 평점만 남기던 기존 방식을 탈피하여, 제품을 재구매하거나 계절이 바뀔 때마다 **여러 차례 사용 기록을 타임라인 형태로 누적**할 수 있습니다.
  - 기록 항목: 별점(1~5점), 개봉일, 사용 기간(예: 3개월), 재구매 의향(Y/N), 피부 반응 태그(트러블, 붉은기, 건조 등), 상세 메모.
- **기술적 / DB 변화**:
  - **신규 테이블 `product_usage_log`**:
    - `id` (INTEGER/SERIAL PK), `user_id`, `product_id`, `rating`, `opened_at`, `duration_days`, `repurchase_intention`, `skin_reactions` (JSON), `memo`, `created_at`, `updated_at`.
  - **4-28 API**: `POST /api/products/{id}/usage-logs` (신규 사용 기록 생성)
  - **4-29 API**: `GET /api/products/{id}/usage-logs` (특정 제품의 내 사용 기록 히스토리 목록 조회)
  - **4-30 API**: `DELETE /api/products/{id}/usage-logs/{log_id}` (사용 기록 삭제)
- **테스트 결과**: 731 passed.

---

### 2.8. PR #172: docs: H-12 온보딩 선택 피부 상태 동의 정책·명세·공통규칙 동기화
- **머지 일시**: 2026-12-29 11:29 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `docs/planning/04_policy-and-edge-cases.md`: 정책 3.1.2 '민감정보/선택정보 분리 동의' 절 신설
  - `docs/02_api-spec.md`: API 명세서 v4.8 갱신
  - `backend/common/rules.md`: 개인정보보호법 준수 처리 규칙 동기화
- **핵심 내용**:
  - 프론트엔드 H가 PR #171에서 구현한 선택 피부 정보 동의 정책을 백엔드 기획 및 시스템 공통 규칙에 명문화.
  - 개인정보보호법 제15조 및 제23조에 의거, 피부 타입 및 피부 고민 정보는 민감 건강정보에 준하여 **필수 약관과 명확히 분리된 별도 선택 동의**를 받아야 하며, 미동의 시에도 핵심 서비스(검색, 성분 분석, 기본 화장대) 이용에 차별을 두지 않음을 규정.

---

### 2.9. PR #171: feat: 온보딩 약관 동의 UI 시안(SVG) 개선 및 [선택] 피부 상태 정보 수집·이용 동의 신설
- **머지 일시**: 2026-12-29 11:04 KST
- **작성자**: H (`zagamer0402` / Joon Hyoung Lee)
- **변경된 주요 파일**:
  - `frontend/assets/onboarding_terms_agreement_mockup.svg`: 고해상도 디자인 시스템 SVG 시안 제작
  - `frontend/docs/온보딩_선택피부정보동의UI구현_v1.0.md`: 상세 구현 가이드 문서
  - `backend/common/schema.sql` / `schema_postgres.sql`: `app_user.skin_condition_agreed` (BOOLEAN DEFAULT 0) 추가
  - `backend/features/auth/service.py`: 회원가입 시 `skin_condition_agreed` 파라미터 처리 및 미동의 시 피부 정보 저장 격리 로직
  - `frontend/src/views/onboarding.js` (또는 온보딩 관련 컴포넌트)
- **사용자 관점 변화 (UI/UX)**:
  - 온보딩 약관 동의 화면에서 기존 단일 동의 구조가 세분화되었습니다:
    1. `[필수] 서비스 이용약관 동의`
    2. `[필수] 개인정보 수집 및 이용 동의`
    3. **`[선택] 피부 상태 정보 수집·이용 동의 (맞춤형 성분 분석 및 추천용)` [신설]**
    4. `[선택] 마케팅 정보 수신 동의`
  - 사용자가 `[선택] 피부 상태 정보 동의`를 체크하지 않으면, 이후 단계의 **피부 타입/피부 고민 설문 단계가 건너뛰어지고(Skip)** 즉시 기본 서비스 화면으로 진입합니다.
- **기술적 / 법적 안전성 변화**:
  - `app_user` 테이블에 `skin_condition_agreed` 컬럼 추가.
  - 미동의 사용자의 경우 백엔드에서 `skin_type`, `skin_concerns`를 `NULL` 또는 빈 배열로 강제 초기화하여 동의 없는 개인 식별 피부 데이터 저장을 원천 차단.
- **테스트 결과**: 722 passed.

---

### 2.10. PR #170: feat: 아카이브 뷰티 다이어리 UI/UX 고도화, API 연동 및 PostgreSQL 기본값 수정
- **머지 일시**: 2026-12-28 17:16 KST
- **작성자**: H (`zagamer0402` / Joon Hyoung Lee)
- **변경된 주요 파일**:
  - `backend/common/schema_postgres.sql`: `daily_skin_notes` 테이블의 boolean 컬럼 디폴트값(`false`) 및 sequence 권한 수정
  - `data/scripts/postgres_db.py`: PostgreSQL 테이블 생성 시 DDL 권한 누락 패치
  - `tests/test_diary.py`: 뷰티 다이어리 CRUD, 날짜별 히스토리, 스킨 노트 연동 테스트 13종 추가
- **사용자 관점 변화 (UI/UX)**:
  - 하단 네비게이션의 [아카이브] 탭 내 '뷰티 다이어리' 화면이 완성되었습니다.
  - 달력에서 원하는 날짜를 선택하여 해당 날짜의 스킨 노트를 열람하거나 작성할 수 있습니다.
  - 오늘의 피부 컨디션 점수(수분, 유분, 트러블, 민감도)를 슬라이더/버튼으로 입력하고, 당일 사용한 스킨케어 제품과 한 줄 메모를 저장할 수 있습니다.
- **기술적 / 백엔드 변화**:
  - PostgreSQL 환경에서 `daily_skin_notes`의 boolean 필드가 SQLite와 다르게 동작하여 발생하던 DDL 오류를 `DEFAULT false`로 통일하고 시퀀스 권한 문제를 해결.
  - 프론트엔드와 `/api/diary` 엔드포인트 간의 계약(Contract)을 실제 검증하는 테스트 스위트 구축.
- **테스트 결과**: 722 passed.

---

### 2.11. PR #168 & PR #169: sync: merge main into develop & merge develop into main
- **머지 일시**: 2026-12-28 16:40 / 16:51 KST
- **작성자**: M (`symin0729`)
- **핵심 내용**:
  - 12/22 발표 이후 M과 H가 각각 진행한 기획 문서 체계 개편(PR #166)과 프론트엔드 아카이브 탭 신설(PR #165, #167) 간의 브랜치 충돌을 깔끔하게 병합 해결하고, `main`과 `develop` 브랜치의 베이스라인을 일치시킴.

---

### 2.12. PR #167: docs: v2 MVP 기능 범위 초안(docs/planning/12_v2-mvp-scope.md) 추가 및 아카이브 머지
- **머지 일시**: 2026-12-28 16:35 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `docs/planning/12_v2-mvp-scope.md`: v2 MVP 핵심 기능 스펙트럼 정의
- **핵심 내용**:
  - 12/22 최종 발표 질의응답 및 사용자 피드백을 수렴하여 v2 MVP의 5대 핵심 가치(V1: 사용 기록 누적, V2: 다 쓴 제품 관리, V3: 사용 기록 수정, V4: 살 때 보여주기, V5: 이브의 사용 기록 요약)를 정식 기획 문서로 공식화.

---

### 2.13. PR #165: feat: 전성분 요약 바텀시트, 뷰티 다이어리 스킨 노트 작성 UI, 하단 네비게이션 5탭 분리
- **머지 일시**: 2026-12-27 22:15 KST
- **작성자**: H (`zagamer0402` / Joon Hyoung Lee)
- **변경된 주요 파일**:
  - `frontend/src/components/navigation.js` (또는 관련 네비게이션 파일): 5개 탭(홈, 탐색, 아카이브, 분석, 마이)으로 하단 글로벌 네비게이션 바 재편
  - `frontend/src/components/ingredient_bottom_sheet.js`: 전성분 요약 바텀시트 컴포넌트 추가
  - `frontend/src/views/diary_note_modal.js`: 스킨 노트 작성 모달 UI 추가
  - `tests/features/test_task02_navigation.py`: 5탭 변경에 맞춘 네비게이션 단위/통합 테스트 수정
- **사용자 관점 변화 (UI/UX)**:
  - **하단 네비게이션 5탭 확립**: 기존 4탭 구조에서 [아카이브] 탭이 독립된 글로벌 네비게이션 항목으로 분리되어 화장대와 다이어리로의 접근성이 획기적으로 개선되었습니다.
  - **전성분 요약 바텀시트**: 제품 카드나 검색 목록에서 전성분을 한눈에 보고 싶을 때 화면 전체를 이동할 필요 없이, 하단에서 부드럽게 올라오는 바텀시트를 통해 20가지 주의 성분, 알레르기 유발 성분, 핵심 효능 성분을 즉시 확인할 수 있습니다.
  - **스킨 노트 작성 UI**: 다이어리에서 그날의 피부 상태와 느낌을 즉각 기록할 수 있는 모달 UI가 추가되었습니다.
- **기술적 변화**:
  - 기존 4탭 기준의 DOM 셀렉터 및 경로를 검증하던 테스트 코드(`test_task02_navigation.py`)를 5탭 체제에 맞게 동기화하여 전체 테스트 그린(Green) 상태 유지.
- **테스트 결과**: 709 passed.

---

### 2.14. PR #166: docs: PRD v6.0 반영, 산출물 문서 번호 체계 재정비 및 미사용 에셋 삭제
- **머지 일시**: 2026-12-27 11:23 KST
- **작성자**: M (`symin0729`)
- **변경된 주요 파일**:
  - `docs/01_prd.md`: PRD v6.0 갱신
  - `docs/planning/`: 문서 번호 체계 재정비 (`09_data-pipeline-design.md`, `10_system-architecture.md`, `11_security-and-privacy.md` 등)
  - `docs/reports/`: 보고서 번호 체계 재정비 (`05_unit-test-report.md` ~ `08_performance-test-report.md`)
  - `docs/archive/`: 구버전 및 미사용 문서 격리 보관
  - 미사용 발표 슬라이드 및 고용량 이미지 에셋 정리 (저장소 용량 최적화)
- **핵심 내용**:
  - 최종 발표 이후 문서가 무질서하게 누적되는 것을 방지하기 위해 PRD v6.0 기준의 일관된 문서 넘버링 체계를 수립하고, 깨진 마크다운 링크들을 일괄 점검하여 CI의 `doc-links` 검사를 정상 통과하도록 조치.

---

### 2.15. PR #179 이후 최신 커밋 (12/29 저녁)
1. **커밋 `71d699c` (2026-12-29 19:46 KST, M)**:
   - `docs/team/M_백엔드.md`에 H 프론트엔드 연동 요청인 **`[M-33] v2 MVP 백엔드 전 기능 구현 완료 및 프론트엔드 연동 요청`**을 작성.
   - 프론트엔드 개발자가 바로 연동할 수 있도록 V1~V6, D5, D10 API 엔드포인트 URL, 페이로드 명세, UI 연동 화면 가이드를 인계.
2. **커밋 `d7431fb` (2026-12-29 20:55 KST, H)**:
   - `docs/team/H_프론트엔드.md`에서 온보딩 선택 피부 동의 UI 작업 항목인 **`[H-12] 온보딩 선택 피부 동의 UI 작업`의 상태를 '끝남'으로 최종 갱신**.
3. **커밋 `fcb8707` (2026-12-29 20:55 KST, H)**:
   - 최신 `develop` 브랜치의 모든 백엔드 및 기획 변경사항을 H의 작업 브랜치인 `feature/work_H`로 머지하여 양 브랜치 간 싱크 완료.

---

## 3. 사용자 화면(UI/UX) 및 기능 변화

12/22 발표 시점의 v1 프로토타입과 비교하여 사용자가 실제로 체감하는 UI/UX 변화는 다음과 같습니다.

```mermaid
graph TD
    subgraph "하단 글로벌 네비게이션 (5탭 체제)"
        T1["홈 (Home)"]
        T2["탐색 (Explore)"]
        T3["아카이브 (Archive) [신설/독립]"]
        T4["분석 (Analysis)"]
        T5["마이 (My Page)"]
    end

    subgraph "아카이브 (Archive)"
        T3 --> V["내 화장대 (Vanity)"]
        T3 --> D["뷰티 다이어리 (Diary)"]
        V --> VF["다 쓴 제품함 (Finished Items) [신규]"]
        D --> SN["스킨 노트 작성 & 조회 [신규]"]
        D --> UL["제품별 사용 기록 히스토리 [신규]"]
    end

    subgraph "온보딩 (Onboarding)"
        O1["이용약관 및 개인정보 수집 (필수)"] --> O2["피부 상태 정보 수집·이용 (선택) [신규]"]
        O2 -->|동의 시| O3["피부 타입/고민 설문 진행"]
        O2 -->|미동의 시| O4["설문 스킵 및 즉시 홈 진입 (프라이버시 격리)"]
    end
```

### 3.1. 하단 글로벌 네비게이션 5탭 체제 확립
- **변경 전 (12/22 발표)**: 홈, 탐색, 분석, 마이페이지의 4탭 체제 (화장대와 다이어리가 마이페이지 하위 메뉴 또는 서브 링크로 분산).
- **변경 후**: **[홈] - [탐색] - [아카이브] - [분석] - [마이]**의 직관적인 5탭 체제로 전면 개편.
- **사용자 가치**: 사용자가 기록하고 관리하는 핵심 공간인 '화장대'와 '다이어리'를 단 한 번의 탭 클릭으로 접근할 수 있게 됨.

### 3.2. 전성분 요약 바텀시트
- **기능**: 제품 상세 페이지로 전체 화면을 이동하지 않고도, 제품 카드나 검색 결과에서 터치 한 번으로 전성분 분석 요약을 아래에서 위로 올라오는 바텀시트 형태로 즉시 확인 가능.
- **표시 정보**: 주의 성분 개수, 알레르기 유발 성분 주의보, 핵심 유효 성분 배지.

### 3.3. 온보딩 [선택] 피부 상태 정보 수집·이용 동의 분리
- **규제 준수 및 UX 개선**: 개인정보보호법에 따라 민감한 피부 상태 정보를 필수 동의에서 제외하고 선택 동의 항목으로 명확히 분리.
- **미동의 UX 지원**: 피부 정보 제공을 원치 않는 사용자는 고민 없이 체크를 해제하고 다음 단계로 넘어갈 수 있으며, 피부 고민 설문 절차가 자동으로 스킵되어 진입 장벽이 크게 낮아짐.

### 3.4. 화장대 "다 썼어요" (공병 관리) 탭
- **기능**: 사용 중인 화장품을 다 썼을 때 기존에는 삭제만 가능했으나, "다 썼어요" 버튼을 통해 공병 보관함으로 보관 가능.
- **사용자 가치**: 내가 과거에 어떤 화장품을 얼마나 오랫동안 다 썼는지 히스토리가 보존되며, 원할 경우 언제든 다시 화장대로 복원 가능.

### 3.5. 제품별 다회 사용 기록(Usage Logs) 누적 및 살 때 보여주기
- **기능**: 하나의 제품에 대해 별점, 개봉일, 사용 기간, 재구매 의향, 피부 반응 태그, 메모를 여러 번 기록 가능.
- **살 때 보여주기**: 제품 상세 페이지나 비교 화면에 진입하면 상단에 내가 과거에 남긴 최근 사용 기록(`my_latest_usage_log`)이 카드로 자동 표시되어 쇼핑 시 실패를 방지.

### 3.6. AI 챗봇 이브(Eve)의 내 사용 기록 요약 및 대체 상품 탐색
- **기능**: 챗봇 대화창에서 내 과거 사용 이력을 자연어로 질문 가능 ("나 저번에 쓴 토너 어땠지?").
- **프라이버시 안심**: 사용자의 개인적인 메모 내용은 인공지능 프롬프트로 전송되지 않으므로 사생활 침해 걱정 없이 사용 가능.
- **대체 상품 추천**: 다 쓴 제품이나 피부에 맞지 않는 제품에 대해 유사 효능이면서 주의 성분이 배제된 대체 제품을 추천받을 수 있음.

---

## 4. 문서·설계·아키텍처 변경

### 4.1. 기획 및 산출물 체계 고도화
- **PRD v6.0 반영 (`docs/01_prd.md`)**: v1 MVP 출시 피드백 반영 및 v2 MVP 기능 스펙 공식 추가.
- **v2 MVP 범위 정의서 신설 (`docs/planning/12_v2-mvp-scope.md`)**: 사용 기록 누적, 공병 관리, 이브 연동, N+1 쿼리 최적화 등 10개 세부 개발 과제 정의.
- **문서 번호 체계 표준화**: 기획 문서(`planning/01~12`), 결과 보고서(`reports/01~08`)로 표준화하고 미사용 구문서는 `docs/archive/` 디렉터리로 분리 보관.

### 4.2. API 명세서 지속적 확장 (`docs/02_api-spec.md` v4.7 → v5.5)
12/22 최종 발표 이후 총 9종의 신규 API 엔드포인트가 설계 및 구현되었습니다.

| 번호 | 엔드포인트 | 메서드 | 설명 | 추가 PR |
| :---: | :--- | :---: | :--- | :---: |
| **4-28** | `/api/products/{id}/usage-logs` | `POST` | 제품별 사용 기록 등록 (별점, 개봉일, 메모 등) | PR #173 |
| **4-29** | `/api/products/{id}/usage-logs` | `GET` | 제품별 사용 기록 히스토리 목록 조회 | PR #173 |
| **4-30** | `/api/products/{id}/usage-logs/{log_id}` | `DELETE` | 제품별 사용 기록 삭제 | PR #173 |
| **4-31** | `/api/vanity/finish` | `POST` | 화장대 제품 "다 썼어요" 완료 처리 | PR #174 |
| **4-32** | `/api/vanity/restore` | `POST` | 다 쓴 제품 화장대로 복원 | PR #174 |
| **4-33** | `/api/products/{id}/usage-logs/{log_id}` | `PUT` | 제품별 사용 기록 수정 | PR #175 |
| **4-34** | `/api/diary/{date}/usage-logs` | `GET` | 특정 일자 다이어리 연계 사용 기록 조회 | PR #177 |
| **4-35** | `/api/products/{id}/alternatives` | `GET` | 성분/카테고리 기반 추천 대체 상품 탐색 | PR #177 |
| **4-36** | `/api/me/skin-consent` | `GET` / `PATCH` | 선택 피부 정보 수집 동의 상태 조회 및 철회/동의 변경 | PR #178 |

### 4.3. 데이터베이스 스키마 확장 (SQLite & PostgreSQL 100% 동기화)
- **신규 테이블**: `product_usage_log` (다회 사용 기록 저장용)
- **수정 테이블 / 컬럼**:
  - `app_user`: `skin_condition_agreed` (BOOLEAN DEFAULT 0) 추가
  - `user_vanity_product`: `is_finished` (BOOLEAN DEFAULT 0), `finished_at` (TIMESTAMP) 추가
  - `daily_skin_notes`: PostgreSQL boolean 기본값(`DEFAULT false`) 및 시퀀스 권한 안정화
- **성능 최적화 복합 인덱스 (3종)**:
  - `idx_usage_logs_user_product` ON `product_usage_log(user_id, product_id)`
  - `idx_usage_logs_user_date` ON `product_usage_log(user_id, created_at)`
  - `idx_vanity_user_finished` ON `user_vanity_product(user_id, is_finished)`

### 4.4. 백엔드 성능 최적화: 다이어리 히스토리 N+1 쿼리 해결
- **문제점**: 다이어리 월간/기간 히스토리 조회 시, 날짜 목록을 순회하며 일자별 스킨 노트, 제품 사용 기록, 다이어리 기록을 매 루프마다 단건 조회하여 날짜 수($N$)에 비례한 DB 부하 발생.
- **해결책 (`backend/features/diary/service.py`)**:
  - `_populate_diary_records_batch` 함수를 도입하여 조회 대상 날짜 리스트 전체를 `WHERE date IN (...)` 단일 쿼리로 배치 패칭한 후 메모리 딕셔너리로 매핑.
  - 쿼리 실행 횟수를 $3N+1$회에서 **3회의 단일 배치 쿼리**로 축소하여 응답 지연 대폭 개선.

---

## 5. 알려진 이슈 / 미완료 항목 / 제출 전 확인 체크리스트

과제 최종 제출 및 평가를 위해 반드시 확인하고 조치해야 할 항목들입니다.

### 5.1. [중요 / 필수 조치] GitHub 저장소 공개(Public) 전환 여부
- **현재 상태 (2026-12-30 확인)**:
  - `gh repo view --json isPrivate,visibility` 확인 결과:
    ```json
    { "isPrivate": true, "visibility": "PRIVATE" }
    ```
  - **위험 요소**: 저장소가 `PRIVATE` 상태로 유지될 경우, 과제 제출 링크를 열람하는 외부 평가자 및 심사위원에게 **404 Not Found** 오류가 발생하여 코드 및 커밋 내역을 확인할 수 없게 됩니다.
  - **조치 방안**:
    - GitHub 웹 저장소 `Settings` → 하단 `Danger Zone` → `Change repository visibility`를 클릭하여 **Public**으로 전환하거나,
    - GitHub CLI 명령어 실행: `gh repo edit --visibility public`

### 5.2. 백엔드 v2 MVP API 프론트엔드 화면 연동 (요청 M-33)
- **현재 상태**:
  - 백엔드 v2 MVP API(4-28 ~ 4-36)는 구현 및 배포, 단위/통합 테스트가 100% 완료되었습니다.
  - 백엔드 담당자 M이 프론트엔드 담당자 H에게 연동 요청 가이드(`docs/team/M_백엔드.md`의 M-33)를 발행한 상태이며, 실제 사용자 UI 화면(화장대 다 쓴 제품 탭 렌더링, 제품 상세 페이지의 `my_latest_usage_log` 위젯 등)과의 최종 연동 작업은 H의 작업 큐에 대기 중입니다.
  - (평가 제출 시 백엔드 기능은 Swagger/ReDoc 및 테스트 스위트로 완벽히 시연 가능함을 명시 권장)

### 5.3. 테스트 및 CI 상태 현황
- **단위/통합 테스트 실행 결과 (2026-12-30 로컬 가상환경 검증)**:
  - **총 772개 테스트 케이스 중 771개 통과 (Passed), 1개 건너뜀 (Skipped), 실패 0건 (Exit Code 0)**.
  - *(참고: 1개 건너뛴 테스트는 로컬에 PostgreSQL 컨테이너가 없을 때 스킵되는 `test_postgres_integration.py`이며, GitHub Actions CI에서는 전용 `postgres:17` 컨테이너 서비스를 통해 정상 통과 확인됨)*
  - 12/21 발표 준비 동결 시점(556 passed) 대비 **+216개의 신규 테스트가 추가**되어 코드 커버리지와 신뢰성이 크게 향상됨.
- **E2E 테스트 CI 환경**:
  - Playwright 기반 E2E 브라우저 테스트는 로컬 환경에서는 정상 통과되나, CI 환경 리소스 절약을 위해 GitHub Actions에서는 브라우저 바이너리 설치 여부에 따라 유연하게 스킵되도록 설정되어 있음.

---

## 6. 최종 제출 기획서·발표자료 반영 포인트 (핵심 요약)

최종 산출물 제출서 및 평가 자료 작성 시 강조해야 할 핵심 포인트는 다음과 같습니다:

1. **규제 준수와 신뢰성 확보 (Legal & Ethics)**: 단순한 기능 추가에 그치지 않고, 개인정보보호법에 의거하여 피부 상태 정보를 [선택 동의]로 분리 설계하고 미동의 시 데이터를 원천 격리하는 컴플라이언스 체계를 완성했습니다.
2. **단회성 평점에서 지속 가능한 '뷰티 아카이빙'으로의 진화 (Core Value)**: v1의 단발성 화장대 평점 한계를 극복하고, 제품별 다회 사용 기록 누적, 다 쓴 제품(공병) 관리, 재구매 시 과거 사용 경험 회상('살 때 보여주기')으로 이어지는 프로덕트 라이프사이클을 완성했습니다.
3. **AI 프라이버시 원칙과 실용적 챗봇 연동 (AI Innovation)**: AI 챗봇 이브(Eve)에 사용 기록 질의 기능을 연동하면서도, 사용자의 민감한 개인 메모는 LLM 컨텍스트에서 배제하는 프라이버시 보호 설계를 철저히 실현했습니다.
4. **대규모 데이터 확장을 고려한 시스템 성능 최적화 (Engineering Rigor)**: 다이어리 히스토리 조회 시 발생하는 N+1 쿼리를 배치 로딩 구조로 전면 개선하고, 주요 조회 경로에 복합 인덱스 3종을 신설하여 프로덕션 수준의 응답 속도를 확보했습니다.
5. **테스트 주도 안정성 (Quality)**: 발표 이후에도 216개 이상의 단위/통합 테스트를 추가 작성하여 전체 770여 개 테스트를 100% 그린(Green) 상태로 유지하며 견고한 품질을 입증했습니다.
