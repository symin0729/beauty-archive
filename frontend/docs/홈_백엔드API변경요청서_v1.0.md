# 홈 화면 신설 및 하단 내비게이션 개편 백엔드 API 변경 요청서 (v1.0)

- **작업 목적**: PM 승인 IA 개편(홈 화면 신설, 하단 4개 탭 구조, 첫 진입/온보딩 /home 이동, 검색 목적 분리)에 따른 백엔드 API/라우트 연동 규격 제안 및 요청
- **분석 및 작성 일자**: 2026-12-13
- **작성자**: H (프론트엔드 · PM)
- **수신자**: M (백엔드 · PR 머지)

---

## 1. 확정 사항

1. **하단 4개 탭 IA 구조 확정**:
   - 1. 홈 (`/home`)
   - 2. 내 화장대 (`/vanity`)
   - 3. 통합 분석 (`/analysis`)
   - 4. 마이 아카이브 (`/me`)
   - 기존 '제품 간 비교' 독립 탭은 제거하고 통합 분석 내부 하위 기능으로 통합.
   - '마이 다이어리'는 MVP 범위에서 제외.
2. **서비스 최초 진입 및 온보딩 후 랜딩 변경**:
   - 세션(`user_id`)이 있는 재방문 사용자는 `/` 진입 시 `/home`으로 303 리다이렉트.
   - 온보딩 2단계(약관 및 연령 확인) 완료 시 게스트 세션 쿠키(`ba_guest`) 발급 후 `/home`으로 303 리다이렉트.
3. **필수 동의 및 게스트 세션 발급 정책 유지**:
   - `agree_terms == 'on'`, `age_confirmed == 'on'` 검증 및 미동의 시 422 반환 유지.
   - 미동의 사용자가 `/home`을 직접 호출하더라도 `require_user_id`를 통해 `NO_USER` 예외 발생 → `/`로 자동 리다이렉트되어 동의 우회 불가.
4. **프로필 저장 후 이동 정책 유지**:
   - 프로필 저장(`POST /profile`) 후 리다이렉트는 별도 승인 전까지 기존 정책인 `/vanity` 유지를 확정.
5. **검색 목적 분리**:
   - 홈 일반 제품 탐색: `GET /search?purpose=explore`
   - 통합 분석 내 제품 비교 탐색: `GET /search?purpose=compare`

---

## 2. 현재 구현

1. **프론트엔드 템플릿 및 레이아웃 준비 완료**:
   - `frontend/base.html`: 하단 4개 탭 및 상단 브랜드 스트립 일반 탐색 검색 링크(`/search?purpose=explore`) 연결 완료.
   - `frontend/features/home/home.html` (신규): 상단 검색창, 5대 카테고리 칩, DB 기반 제품 둘러보기 피드 그리드 구축.
   - `frontend/features/products/detail.html` (신규): 제품 기본 정보, 기능성 정보, 향료/알레르기 고시 성분, 전성분 목록 및 화장대 추가/비교 연동 마크업 완성.
   - `frontend/features/products/search.html`: `purpose=explore` 시 비교 바구니 숨김, 카드 액션(화장대 추가/비교) 및 `/home` 뒤로가기 분기 적용.
   - `frontend/features/analysis/home.html`: 서브 내비게이션(`[루틴 분석]`, `[제품 간 비교]`)을 통한 화면 전환 구조 구성.
2. **백엔드 현황**:
   - `GET /` 및 `POST /start`는 여전히 `/vanity`로 리다이렉트 중.
   - `GET /home` 및 `GET /products/{product_id}` SSR 라우트 미등록.
   - `backend/features/products/pages.py`의 `PURPOSES`는 `("vanity", "replace", "compare")`로 `explore` 누락.

---

## 3. 문제점

1. 신규 사용자가 앱 온보딩 직후 제품이 없는 빈 화장대(`/vanity`)로 떨어져 서비스 탐색 및 사용 동기가 저하됨.
2. 제품 검색이 화장대 추가 기능에 종속되어 있어, 일반적인 제품 성분 탐색 목적의 검색 진입점이 부재함.
3. 백엔드에서 `purpose=explore` 파라미터 미지원 시 검색 화면에서 유효하지 않은 목적으로 취급될 위험이 있음.

---

## 4. 제안 사항 (M 백엔드 담당자 요청)

### A. 신규/수정 페이지 라우트 구현 요청
1. **`GET /home`**:
   - 인증: `user_id: int = Depends(require_user_id)` (미동의 시 `/` 리다이렉트)
   - 템플릿: `features/home/home.html`
   - 컨텍스트:
     - `items`: `SELECT product_id, product_name, brand, category, volume, image_url, verification_status FROM product` 기반 목록 (20~24건)
     - `vanity_product_ids`: `vanity_service.product_ids(db, user_id)` 결과 (`set[int]`)
2. **`GET /products/{product_id}`**:
   - 인증: `user_id: int = Depends(require_user_id)`
   - 템플릿: `features/products/detail.html`
   - 컨텍스트:
     - `product`: `service.get_product_facts(db, product_id)` 결과 (기존 `ProductDetail` 스키마 100% 호환)
     - `in_vanity`: 현재 사용자 화장대 등록 여부 (`bool`)
     - `back_url`: `"/search?purpose=explore"`
   - 예외 처리: 미등록 제품 ID 요청 시 `PRODUCT_NOT_FOUND` (404) 공통 오류 화면
3. **`GET /search?purpose=explore` 지원**:
   - `backend/features/products/pages.py`의 `PURPOSES`에 `"explore"` 추가: `("vanity", "replace", "compare", "explore")`

### B. 첫 진입 및 온보딩 리다이렉트 갱신
1. `backend/features/profile/pages.py`:
   - `GET /` (`start_page`): 로그인 세션 존재 시 `RedirectResponse("/home", status_code=303)`
   - `POST /start` (`start`): 온보딩 완료 시 `RedirectResponse("/home", status_code=303)`
   - `POST /profile`: 기존 `/vanity` 유지
2. `backend/features/auth/service.py`:
   - `DEFAULT_RETURN_TO = "/home"`
   - `SAFE_PATH_PREFIXES`에 `"/home"` 추가
3. `tests/features/profile/test_start.py`:
   - 라인 18, 65의 리다이렉트 단언문을 `/home`으로 갱신

---

## 5. 코드 변경 여부 및 수정 대상

- **프론트엔드 코드 변경**: 완료 (템플릿 7종 및 CSS 2종 수정/추가 완료)
- **백엔드 코드 변경**: **미수정** (본 요청서를 통해 백엔드 M에게 작업 위임)
- **테스트 결과**: 전체 127개 테스트 100% 통과 (`127 passed in 36.02s`)

---

## 6. 미검증 사항

- 백엔드 `GET /home` 및 `GET /products/{product_id}` 라우트 실서버 마운트 후의 엔드투엔드 렌더링 동작 검증 (M 구현 후 통합 검증 예정).
- 모바일 실기기에서의 홈 검색창 및 카테고리 칩 터치 인터랙션.
