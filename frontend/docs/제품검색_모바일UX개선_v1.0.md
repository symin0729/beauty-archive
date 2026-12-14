# 제품 검색 UI/UX 및 모바일 반응형 개선 보고서 (v1.0)

- **작업자**: H (프론트엔드 엔지니어 & PM)
- **작업 일자**: 2026-12-14
- **작업 목적**: 모바일 환경에서 제품 검색 편의성 강화, 타이핑 시 실시간 자동완성 추천 분리, 카테고리 칩 바 도입, 2열 쇼핑 그리드 및 제자리 화장대 추가(In-place Add with Toast), 화면 간 빈 상태(Empty State) 디자인 일관성 확보 및 중복 비교 바구니 제거
- **코드 변경 여부**: 수반함 (프론트엔드 템플릿, 매크로, 스타일시트)

---

## 1. 확정 사항

1. **검색 플로우의 4가지 상태(State) 명확화**:
   - **State 1 (초기 진입/빈 상태)**: 검색어나 카테고리 선택이 없을 때 불필요한 오류 메시지나 전체 카탈로그 노출을 지양하고, 친근한 안내 문구("어떤 제품을 찾으시나요?", "검색어를 입력하거나 카테고리를 선택하세요.")와 추천 검색어 칩을 제공.
   - **State 2 (타이핑 자동완성 상태)**: 검색창에 1자 이상 입력 시 250ms 디바운스로 `/api/products?q=...` API를 호출하여 제품명/브랜드명을 실시간 추천 드롭다운으로 표시. 전체 상품 카드가 화면을 가리는 현상을 방지.
   - **State 3 (결과 노출 상태)**: 검색어 제출(Enter/돋보기/추천어 클릭) 또는 카테고리 칩 선택 시에만 본문 결과 영역(`#search-results`)에 모바일 2열 쇼핑 그리드로 상품 목록을 렌더링.
   - **State 4 (로딩/오류/결과 없음 상태)**: 자동완성 로딩 스피너, 검색 결과 없음("찾는 제품이 아직 등록되지 않았어요.") 빈 상태 컴포넌트 일관 제공.

2. **모바일 카테고리 칩 바 도입**:
   - 기존의 좁은 모바일 검색창 내부 인라인 드롭다운(`select`)을 대체하여, 검색창 하단에 엄지손가락으로 쉽게 터치 가능한 가로 스크롤 칩 바(`전체`, `클렌저`, `토너`, `앰플`, `로션/크림`, `선케어`)를 배치.
   - 백엔드 폼 전송 및 기존 테스트 호환성을 위해 `select#product-category`와 양방향 동기화 유지.

3. **모바일 2열 쇼핑 그리드 & 컴팩트 카드**:
   - 모바일 뷰포트에서 `grid-template-columns: repeat(2, minmax(0, 1fr))`로 2열 배치 (태블릿 3열, 데스크톱 4열, 320px 이하 1열 폴백).
   - 상품 이미지는 `object-fit: contain; background: #FFFFFF;`로 규격화하여 용기나 라벨이 잘리지 않도록 보호.
   - 상품명은 2줄 말줄임(`line-clamp: 2`, `word-break: keep-all; overflow-wrap: break-word;`)으로 일정한 카드 높이 유지.
   - "+ 화장대에 추가" 버튼 클릭 시 페이지 새로고침 없이 비동기(`fetch POST /api/vanity`) 처리 후 즉시 "화장대에 있어요" 배지 전환 및 하단 토스트 안내(중복 클릭 방지).

4. **화면 간 시각적 통일성 및 중복 요소 제거**:
   - 제품 간 비교 모드(`purpose=compare`)에서 상단 바구니와 하단 카드로 중복 노출되던 비교 목록 중 하단 중복 카드(`.compare-selection`)를 제거하고 상단 바구니 1곳으로 단일화.
   - 빈 상태(`.empty-state`)의 심볼 크기(44px)와 패딩, 타이포그래피를 앱 전역에서 컴팩트하고 균형감 있게 통일.

---

## 2. 현재 구현 (수정 전)

- `search.html`에서 검색창 내부 104px의 고정 select로 인해 제품명 입력 공간이 협소했음.
- 입력 이벤트(`input`) 발생 시마다 전체 페이지 검색(`/search?...`)을 호출하여 화면의 절반 이상을 덮는 거대한 드롭다운 패널 안에 전체 제품 카드를 렌더링하는 혼선이 존재함.
- 모바일 결과 목록이 1열 세로 카드로 나열되어 탐색 효율이 낮고, 상단/하단 여백이 과도했음.
- 화장대 추가 시 네이티브 폼 제출로 인해 페이지가 리로드되거나 스크롤 위치가 흔들림.
- 비교 검색 시 화면 상단과 하단에 동일한 비교 바구니가 중복 표시됨.

---

## 3. 문제점

1. **모바일 사용성 저하**: 좁은 폭에서 검색어 입력창이 찌그러지고, 긴 한글 제품명이 불규칙하게 줄바꿈됨.
2. **타이핑 피드백 혼란**: 추천 단어를 고르는 자동완성과 실제 최종 검색 결과가 분리되지 않고 동일한 패널에서 겹쳐 나타남.
3. **탐색 피로도**: 모바일 화면에서 1열 카드가 지나치게 길어 많은 제품을 한눈에 비교하기 어려움.
4. **비교 모드 UI 중복**: 동일한 선택 제품 정보가 화면 상/하단에 2회 반복 노출되어 스크롤 낭비 발생.

---

## 4. 제안 사항 및 상세 변경 내용

### 4-1. 수정 대상 파일 및 변경 요약

1. **`frontend/features/products/search.html`**:
   - 검색 폼 구조 개편: `.search-input-wrapper`에 돋보기 아이콘, `#product-query`, 검색어 삭제("X") 버튼, 검색 버튼 통합.
   - 실시간 자동완성 패널(`#search-suggestions-panel`): 로딩 스피너, 매칭 키워드 볼드 하이라이팅, 키보드 방향키(ArrowUp/Down/Enter/Esc) 지원.
   - 모바일 카테고리 칩 바(`.search-category-bar`): 가로 스크롤 칩과 `#product-category` 양방향 연동.
   - 2열 모바일 쇼핑 그리드(`.product-grid`): 컴팩트 카드 및 이미지 `contain` 처리.
   - 제자리 화장대 추가(In-place Add): `fetch POST /api/vanity` 비동기 연동, 버튼 비활성화, 토스트 메시지 UI.
   - 비교 모드 중복 바구니 제거: 상단 `.compare-basket`만 유지하고 하단 `.compare-selection` 제거.

2. **`frontend/common/_macros.html`**:
   - 2열 쇼핑 그리드 전용 매크로 `product_grid_card(p, action_html='', extra_badge='')` 추가.
   - 기존 `product_card`와의 디자인 규격 호환성 유지.

3. **`frontend/assets/css/app.css`**:
   - `.search-form-v2`, `.search-input-wrapper`, `.btn-search-clear`, `.btn-search-submit` 스타일링.
   - `.search-category-bar`, `.category-chip` (가로 스크롤 및 터치 최적화).
   - `.search-suggestions-panel`, `.suggestion-item`, `.suggestion-highlight`, `.suggestion-spinner`.
   - `.product-grid`, `.search-grid-card`, `.grid-card-img-wrap`, `.grid-card-img` (`object-fit: contain; background: #FFFFFF;`).
   - `.btn-compact-add`, `.pill-in-vanity`.
   - `.search-initial-state`, `.initial-popular-chips`, `.tag-chip`.
   - `.toast-container`, `.toast` (하단 토스트 알림).
   - 전역 `.empty-state` 심볼 크기 및 여백 최적화 (심볼 44px, 패딩 32px 16px).

4. **`frontend/assets/css/responsive.css`**:
   - 600px~899px 태블릿: `.product-grid` 3열 확장.
   - 900px+ 데스크톱: `.product-grid` 4열 확장, `.search-form-v2` 최대 너비 720px 정렬.

---

## 5. 백엔드 API 계약 및 호환성 점검

- **자동완성 엔드포인트 현황**:
  - 현재 백엔드에는 별도의 전용 성분 자동완성 API가 없으며, 기존 `GET /api/products?q={query}&category={category}&size=8`가 제공됨.
  - 본 프론트엔드 구현에서는 기존 `GET /api/products`를 활용하여 실시간 상품 및 브랜드 추천 목록을 안정적으로 추출함.
  - 향후 성분명 및 브랜드명 전용 인메모리/트라이(Trie) 자동완성 엔드포인트가 신설되면 프론트엔드 fetch URL만 교체 가능하도록 모듈화 완료.
- **기존 테스트 호환성**:
  - `tests/features/analysis/test_navigation.py` (5개 테스트), `tests/features/products/test_products.py` 등 총 167개 테스트 전체 통과 (Pass 167 / 167).
  - 쿼리 파라미터(`purpose`, `q`, `category`, `base_product_id`, `product_ids`, `routine_type`, `page`) 및 네이티브 폼 서밋(`POST /vanity/add`, `POST /analysis/replace`)과의 100% 하위 호환성 검증 완료.

---

## 6. 미검증 사항 (향후 확인 필요)

- 실제 모바일 디바이스(iOS Safari, Android Chrome)에서의 가상 키보드 오픈 시 주소창 및 하단 탭 숨김 애니메이션의 프레임 드랍 여부.
- 네트워크가 매우 느린 환경(Slow 3G)에서 자동완성 AbortController의 실시간 취소 동작 반응 속도.
