# Beauty Archive — UI/UX 감사 및 개선 검토 보고서 (Phase 1)

**문서 버전**: 1.0.0  
**작성 일자**: 2026-12-19  
**대상 브랜치**: `feature/work_H`  
**감사 범위**: 기존 MVP 전 화면 UI/UX 감사 (소스 코드 수정 없는 순수 진단 보고서)  
**핵심 제약**: 하단 5개 네비게이션 탭 유지 (홈 / 탐색 / 화장대 / 성분 분석 / 마이 아카이브), 금지 기능 배제 (AI 챗봇, 피부 진단, 위험도 신호등 등)

---

## 1. Executive Summary (경영진 요약)

본 감사는 `symin0729/beauty-archive` 저장소의 `feature/work_H` 브랜치를 대상으로 진행되었습니다. 기획 문서(`docs/planning/*`)와 규칙(`CLAUDE.md`, `01_공통규칙.md`) 및 실제 프론트엔드/백엔드 구현 코드를 대조하여, **기존 MVP 기능 범위 내에서 사용성, 가독성, 일관성 및 모바일 반응형 경험**을 진단했습니다.

### 주요 감사 결과 요약

1. **하단 5탭 네비게이션 정합성 결함 (P0/P1)**:
   - 기획 및 사용자 제약사항은 5개 탭(`홈`, `탐색`, `화장대`, `성분 분석`, `마이 아카이브`) 체제이나, 공통 스타일시트(`frontend/assets/css/app.css`)에 과거 4탭 시절의 `.tab-item { width: 25%; max-width: 25%; }`가 잔존하여 플렉스박스 자동 수축에 의존하는 레이아웃 불안정성이 확인되었습니다.
   - 제품 상세(`frontend/features/products/detail.html`), 성분 검색/상세(`frontend/features/ingredients/search.html`, `detail.html`) 진입 시 `active_tab`이 `home`으로 하드코딩되어 있어, 탐색 탭에서 유입된 사용자의 컨텍스트 위치가 '홈'으로 오표기되는 문제가 존재합니다.

2. **홈 화면의 미구현 기능 노출 및 기획 정책 위반 (P0)**:
   - `frontend/features/home/home.html`에 노출되는 "오늘의 다이어리" 캘린더 위젯은 날짜 클릭 및 "기록하기" 버튼이 모두 `/me`로 연결되나, 실제 `/me`에는 다이어리 작성/저장 기능이 전무하여 사용자를 기만하는 더미 UI로 동작합니다.
   - 루틴 대시보드 카드에 "겹침 N건 · 유의", "겹침 없음 · 양호", "향료 · 25종 주의" 등 공통규칙 1.1 및 1.4(성분 중복을 위험/효능의 척도로 단정하거나 신호등식 안전/위험 판단 금지)를 위반하는 카피가 사용되고 있습니다.

3. **탐색/검색 화면의 깜빡임 및 기능 누락 (P1)**:
   - `frontend/features/products/search.html`에서 쿼리 파라미터가 없을 때 `<style>body { visibility: hidden; }</style>`을 주입하여 강제 리다이렉트(`location.replace('/search?purpose=vanity&view=all');`)하는 취약한 패턴이 적용되어 있어 하얀 화면 깜빡임이 발생합니다.
   - 탐색 모드(`purpose == 'explore'`) 카드 목록에서 백엔드 기획상 비교 바구니 추가 기능이 허용되어 있음에도 "+ 비교에 담기" 액션 버튼이 누락되어 있어 제품 상세로 우회 진입해야 하는 동선 단절이 있습니다.

4. **모바일 반응형(360px~390px) 및 터치 타깃 (P1/P2)**:
   - 비교 분석표(`frontend/features/analysis/compare.html`)의 최소 너비가 `min-width: 420px`로 고정되어 있어 360px~390px 뷰포트에서 가로 스크롤이 강제됩니다. 첫 열 고정(`sticky`)은 정상 작동하나 성분명이 길 경우 줄바꿈과 행 높이 불균형이 발생합니다.
   - 인라인 스타일이 광범위하게 산재(`search.html`, `home.html` 등)하여 디자인 토큰(`app.css`)의 재사용성과 다크/라이트 테마 유지보수성을 저해하고 있습니다.

5. **계정 관리 및 네비게이션 이탈 (P1)**:
   - `frontend/features/profile/profile.html`의 프로필 수정 화면 내 "건너뛰기" 버튼이 마이페이지(`/me`)가 아닌 화장대(`/vanity`)로 하드코딩되어 있어 의도치 않은 화면 이동을 유발합니다.
   - 회원 탈퇴 확인 모달(`frontend/common/components/confirm.html`)에서 탭 숨김 변수 불일치(`hide_bottom_tabs` vs `show_bottom_tab`)가 관찰되었습니다.

---

## 2. Current Five-Tab Navigation Verification (하단 5탭 네비게이션 검증)

### 2.1 탭 구조 검증
- **요구 탭 구조**: `1. 홈 (/home)`, `2. Explore (/explore)`, `3. Vanity (/vanity)`, `4. Analysis (/analysis)`, `5. My Archive (/me)`
- **구현 상태 (`frontend/base.html` L82-L135)**:
  ```html
  <nav class="bottom-tab-nav" aria-label="하단 네비게이션">
    <a href="/home" class="tab-item {% if active_tab == 'home' %}active{% endif %}" ...>홈</a>
    <a href="/explore" class="tab-item {% if active_tab == 'explore' %}active{% endif %}" ...>탐색</a>
    <a href="/vanity" class="tab-item {% if active_tab == 'vanity' %}active{% endif %}" ...>화장대</a>
    <a href="/analysis" class="tab-item {% if active_tab == 'analysis' %}active{% endif %}" ...>성분 분석</a>
    <a href="/me" class="tab-item {% if active_tab == 'profile' %}active{% endif %}" ...>마이 아카이브</a>
  </nav>
  ```
  - 5개 탭의 순서와 라우팅 경로는 정확히 일치합니다.

### 2.2 확인된 결함 및 충돌
1. **CSS 폭 분할 오류 (`frontend/assets/css/app.css` L794-L795)**:
   ```css
   .tab-item {
     width: 25%;
     max-width: 25%;
     ...
   }
   ```
   - 과거 4탭 기준 `width: 25%`가 그대로 남아 있어 5개 아이템 배치 시 부모 컨테이너(100%) 대비 합계 125%가 되어 flex-shrink에 의존하게 됩니다. 기기에 따라 미세한 픽셀 밀림이나 터치 영역 비대칭을 유발할 수 있으므로 `flex: 1; max-width: none;` 또는 `width: 20%;`로 수정이 필요합니다.
2. **`active_tab` 컨텍스트 오염**:
   - `frontend/features/products/detail.html` (L4): `{% set active_tab = 'home' %}`
   - `frontend/features/ingredients/search.html` (L7): `{% set active_tab = 'home' %}`
   - `frontend/features/ingredients/detail.html` (L7): `{% set active_tab = 'home' %}`
   - 사용자가 하단 "탐색" 탭을 통해 제품 상세나 성분 사전을 조회하면, 활성 탭 인디케이터가 "홈"으로 튀어 사용자가 길을 잃게 됩니다. 이 화면들은 `active_tab = 'explore'`로 지정되어야 합니다.
3. **기획 문서와의 충돌**:
   - `docs/planning/02_screen-design.md` 7-1절에는 "하단 4개 탭 (홈, 화장대, 분석, 마이)"으로 문서화되어 있으나, 이후 `docs/planning/08_home-tab-restructure.md` 및 본 과업 제약사항에서 "5개 탭(탐색 포함)"으로 확정되었습니다. 문서 간 개정이 누락된 상태입니다.

---

## 3. Screen-by-Screen Audit (화면별 세부 감사)

### 3.1 공통 레이아웃 및 디자인 시스템 (Shared Layout & Design System)
- **점검 파일**: `frontend/base.html`, `frontend/assets/css/app.css`, `frontend/assets/css/responsive.css`
- **관찰 결과**:
  - `viewport-fit=cover` 메타 태그가 선언되어 있고 CSS에 `env(safe-area-inset-bottom)`이 `app.css` L790에 반영되어 있어 모바일 노치 및 홈 인디케이터 간섭은 적절히 방어되어 있습니다.
  - 헤더 로고 크기(`height: 28px;`)와 정렬은 안정적이나, 데스크톱/태블릿 뷰에서 최대 너비 제한(`max-width: 480px; margin: 0 auto;`)이 모바일 래퍼를 기준으로 중앙 정렬되어 있습니다.
  - 버튼 최소 터치 타깃이 모바일에서 44px 이상을 유지하는 공통 클래스(`.btn`)가 정의되어 있으나, 일부 텍스트 링크 및 태그 칩(`.tag-chip`, `.synonym-chip`)의 패딩이 상하 2~4px 수준으로 터치 미스가 발생할 수 있습니다.

### 3.2 홈 화면 (Home)
- **점검 파일**: `frontend/features/home/home.html`
- **관찰 결과**:
  - **캘린더/다이어리 더미 UI (P0)**:
    - L120-L179에 "오늘의 다이어리" 영역이 구현되어 전월/익월 내비게이션, 일자별 그리드가 렌더링됩니다.
    - 그러나 모든 날짜 클릭(`calendar-day`) 및 상단 "기록하기" 버튼이 일괄 `/me`로 링크되어 있습니다. `/me`는 마이페이지이며 일자별 피부 다이어리나 메모를 작성/저장하는 기능이 없습니다. 사용자에게 미구현 기능을 제공하는 것처럼 오인시키는 치명적인 UX 문제입니다.
  - **위험/안전 편향 문구 (P0)**:
    - L63-L72 "조합 체크": `겹침 N건 · 유의` / `겹침 없음 · 양호`라는 문구가 노출됩니다.
    - L76-L86 "주의 성분 모니터링": `향료 · 25종 주의` 문구가 노출됩니다.
    - 이는 '성분 중복을 위험/효능의 척도로 단정하지 않고 객관적 정보만 제공한다'는 공통규칙 1.1 및 1.4에 직접 위배됩니다. "유의/양호/주의" 대신 "성분 중복 N건", "식약처 고시 알레르기 유발 성분 N종 포함" 등 중립적 팩트 중심으로 변경되어야 합니다.
  - **공백 및 시각 계층 (P2)**:
    - 상단 브랜드 헤더와 메인 히어로 배너 간 여백이 다소 크고, 캘린더 영역이 모바일 화면 높이의 약 40%(~320px)를 차지하여 정작 사용자의 루틴 요약 및 핵심 액션 버튼이 스크롤 아래로 밀려납니다.

### 3.3 탐색 및 제품/성분 검색 (Explore & Search)
- **점검 파일**: `frontend/features/products/search.html`, `detail.html`, `frontend/features/ingredients/search.html`, `detail.html`
- **관찰 결과**:
  - **화면 깜빡임 리다이렉트 트릭 (P1)**:
    - `search.html` L12:
      ```html
      <style>body { visibility: hidden; }</style>
      <script>location.replace('/search?purpose=vanity&view=all');</script>
      ```
      백엔드 라우터에서 302/307 리다이렉트를 처리하지 않고 클라이언트 렌더링 단계에서 인라인 스크립트로 처리하여 흰 화면 깜빡임이 발생합니다.
  - **인라인 스타일 과다 (P2)**:
    - `search.html` L161-L255에 걸쳐 `style="font-size: 1.1rem; font-weight: 700; ..."` 등 수십 줄의 하드코딩된 인라인 스타일이 적용되어 있어 전역 디자인 토큰과의 연동이 깨져 있습니다.
  - **탐색 그리드 액션 불균형 (P1)**:
    - 탐색 탭(`purpose == 'explore'`) 목록 카드에서 "+ 화장대에 추가" 버튼만 제공되고, 비교 바구니에 담는 액션이 제공되지 않습니다. 제품 상세로 들어가지 않고 목록에서 바로 비교 후보로 담을 수 있는 액션 추가가 필요합니다.
  - **성분 사전 검색 빈 상태 (Empty State) (P2)**:
    - `ingredients/search.html`에서 검색 결과가 없을 때 가이드 문구("검색어를 다시 확인해보세요")만 노출되며, 유사 성분 추천이나 검색어 초기화 버튼이 미비합니다.

### 3.4 화장대 (Vanity)
- **점검 파일**: `frontend/features/vanity/vanity.html`, `frontend/features/vanity/add.html`
- **관찰 결과**:
  - **루틴 카드 가독성**:
    - 아침(Morning) / 저녁(Evening) 루틴 및 스페셜 케어로 구분되어 있으며, 단계별 슬롯 배치가 직관적입니다.
  - **빈 슬롯 터치 타깃 및 피드백 (P1)**:
    - 빈 슬롯 추가 버튼(`+`)의 터치 영역이 다소 협소하여 360px 기기에서 오동작 가능성이 있습니다.
    - 제품 삭제 시 즉시 확인 팝업 없이 진행되거나 토스트 피드백이 불명확한 케이스가 있어 오삭제 방지 UX 강화가 권장됩니다.
  - **제품 추가 화면 (`add.html`)**:
    - 검색창과 카테고리 필터 간 시각적 구분이 명확하나, 이미 내 화장대에 등록된 제품에 대한 배지 표시("이미 등록됨")가 딤드(dimmed) 처리만 되어 있어 추가 불가 사유 안내가 부족합니다.

### 3.5 성분 분석 및 비교 (Analysis & Comparison)
- **점검 파일**: `frontend/features/analysis/home.html`, `compare.html`, `result.html`, `replace.html`, `replace_result.html`, `replace_vs.html`, `routine_matrix.html`, `history.html`, `analysis_report.css`, `comparison_cards.css`
- **관찰 결과**:
  - **비교 화면 모바일 수평 스크롤 (P1)**:
    - `compare.html`의 비교 테이블은 `min-width: 420px;`로 고정되어 있어 모바일 화면(360~390px)에서 가로 스크롤이 발생합니다.
    - 첫 번째 기준 제품 열이 `position: sticky; left: 0;`로 고정되는 것은 우수하나, 성분 수가 50개를 넘어갈 경우 세로 스크롤 시 상단 헤더 제품명이 가려져 어떤 제품의 성분인지 확인하기 어렵습니다. `sticky` 헤더 보강이 필요합니다.
  - **결과 리포트 정보 계층 (`result.html`)**:
    - 결론 요약 카드(`rpt-conclusion-card`) -> 공통 성분 섹션 -> 기능성 중복 섹션 -> 주의 필요 성분 순으로 배치되어 정보 계층 구조는 매우 훌륭합니다.
    - 단, 공통 성분 목록이 길어질 때 "더보기" 접기/펼치기 기능이 없는 긴 리스트의 경우 페이지 전체 길이가 과도하게 늘어납니다.
  - **데이터 부재 및 한계 고지**:
    - 전성분 미제공 제품인 경우 "전성분 정보가 등록되지 않은 제품입니다"라는 안내 카드가 정상 렌더링되며, 분석 결과 하단에 "본 분석은 식약처 및 공공 데이터에 기반하며 개별 피부 적합성을 보증하지 않습니다"라는 법적 한계 고지가 명확히 표기되어 있습니다.

### 3.6 마이 아카이브 및 프로필 (My Archive & Profile)
- **점검 파일**: `frontend/features/profile/me.html`, `profile.html`, `privacy.html`
- **관찰 결과**:
  - **프로필 수정 건너뛰기 오작동 (P1)**:
    - `profile.html` L162: `<a href="/vanity" class="btn btn-secondary">건너뛰기</a>`
    - 마이 아카이브(`/me`)에서 프로필 수정에 진입한 사용자가 "건너뛰기"를 누르면 `/me`로 복귀해야 하나, `/vanity`(화장대)로 이동하여 네비게이션 흐름을 왜곡합니다.
  - **회원 탈퇴 확인 모달 변수 불일치 (P1)**:
    - `frontend/common/components/confirm.html` L5: `{% set hide_bottom_tabs = true %}`
    - `frontend/base.html` L82: `{% if show_bottom_tab %}`
    - 템플릿 변수명이 상이하여 모달 표시 시 하단 탭 바가 의도대로 가려지지 않고 모달 뒤에 남아 터치 간섭을 일으킬 가능성이 있습니다.
  - **마이페이지 정보 구조**:
    - 저장한 분석 이력(`history.html` 링크), 내 화장대 요약, 개인정보 처리방침 및 회원 탈퇴 동선이 깔끔하게 정리되어 있습니다.

---

## 4. Mobile Responsiveness Issues (모바일 반응형 이슈)

### 4.1 360px ~ 390px 뷰포트 레이아웃 진단
1. **360px (Android 소형 기기, Galaxy S 계열 등)**:
   - `compare.html`: 가로 폭 420px 강제로 인해 가로 스크롤바가 노출되며, 좌측 기준 컬럼 너비(140px)로 인해 비교 제품 컬럼의 성분명이 한 글자 단위로 어색하게 줄바꿈됨.
   - `home.html`: 캘린더 요일 헤더(일~토)의 폰트 크기와 셀 패딩이 좁아 텍스트가 셀 밖으로 밀리거나 가독성 저하.
2. **375px (iPhone SE, iPhone 12/13 mini)**:
   - 비교 화면 가로 스크롤 여전히 발생.
   - 검색 필터 태그 칩 영역의 가로 플렉스 줄바꿈 시 상하 간격(gap) 불균형 발생.
3. **390px (iPhone 14/15 기본형)**:
   - 일반 카드 그리드 및 탭 바 레이아웃은 비교적 안정적으로 표시됨.

### 4.2 터치 타깃 및 안전 영역 (Touch Targets & Safe Areas)
- 하단 네비게이션 바는 `padding-bottom: env(safe-area-inset-bottom, 16px)`이 적용되어 iPhone 하단 홈 바와 겹치지 않음.
- 상단 고정 헤더(`position: fixed; top: 0;`) 뒤에 메인 컨텐츠 영역의 `padding-top: 56px;`가 일관되게 주어져 있어 컨텐츠 잘림 현상 없음.
- 다만, 태그 칩(`.synonym-chip`, `.filter-chip`)의 클릭 영역이 Apple/Google 권장 기준(44x44px)에 못 미치는 28~32px 높이로 구성되어 있어 엄지손가락 터치 시 주변 요소를 잘못 누를 위험이 있음.

---

## 5. Interaction and Feedback Issues (인터랙션 및 피드백 이슈)

1. **로딩 상태 (Loading State) 결여**:
   - 제품 비교 분석 요청(`/analysis/compare`) 또는 대체재 탐색 요청 시 전성분 매칭 연산이 수행되는 동안 버튼 스피너나 로딩 오버레이가 미비하여 사용자가 중복 클릭할 가능성이 있습니다.
2. **피드백 일관성 (Toast / Alert)**:
   - 화장대 추가 완료 시 상단 토스트 메시지가 표시되나 지속 시간이 1.5초로 너무 짧아 긴 제품명을 확인하기 전에 사라집니다. (권장: 2.5~3초)
3. **모달 및 바텀시트 동작**:
   - 모달 백드롭 클릭 시 닫기 동작은 정상 지원되나, Esc 키 이벤트 핸들러가 누락된 화면이 일부 존재하여 웹 접근성(A11y) 기준에 미달합니다.

---

## 6. Analysis Result Readability (분석 결과 가독성 및 표현)

### 6.1 요약 정보와 상세 데이터 분리
- `frontend/features/analysis/result.html`의 리포트 구조는 우수합니다. 상단 "결론 카드"에서 핵심 중복 성분 수와 기능성 겹침 여부를 3줄 이내로 요약하고, 하단 아코디언에서 전성분 매칭표를 제공하여 점진적 정보 공개(Progressive Disclosure) 원칙에 부합합니다.

### 6.2 공통 성분 및 기능성 카테고리 중복 표현
- 공통 성분 표시 시 성분 배지에 공식 한글 표준명이 적용되어 명확합니다.
- 식약처 고시 기능성 성분(미백: 나이아신아마이드, 아스코빅애씨드 등 / 주름개선: 아데노신, 레티놀 등)의 중복을 별도 카드 섹션으로 분리하여 사용자가 고기능성 성분의 중복 여부를 즉시 파악할 수 있습니다.

### 6.3 원본 성분 순서 보존 및 미제공 데이터
- 전성분 표시 시 함량 순서(원문 순서)가 보존되어 렌더링됩니다.
- "성분 미제공" 상태인 경우 회색 배지 및 안내 문구를 통해 허위 분석을 방지하고 있습니다.
- **금지 사항 준수 여부**: 본 화면에서 피부 타입별 위험도, 화장품 성분 안전 등급(EWG 등) 신호등, 부작용 확정 단정 문구는 일절 포함되어 있지 않아 프로젝트 규칙을 철저히 준수하고 있습니다.

---

## 7. Unnecessary or Misleading UI Elements (불필요하거나 오해를 부르는 UI)

다음 항목들은 사용자를 혼란스럽게 하거나 제품 규칙을 위반하므로 개선 또는 정리가 필요합니다.

### 7.1 홈 화면 "오늘의 다이어리" 캘린더 위젯
1. **현재 동작**: 월간 달력 날짜를 누르거나 "기록하기"를 누르면 `/me`로 이동함.
2. **혼란 유발 사유**: `/me`에는 피부 기록이나 일기 작성 기능이 없어 사용자가 링크 오류로 인식함.
3. **권장 조치**: 신규 다이어리 기능을 추가하는 것은 금지 제약이므로, 캘린더/다이어리 더미 UI를 즉시 제거하거나 순수 "내 화장대 루틴 달성/기록 요약" 뷰로 전환해야 함.
4. **관련 파일**: `frontend/features/home/home.html` (L120-L179)

### 7.2 홈 화면 루틴 대시보드의 "유의 / 양호 / 주의" 단정 카피
1. **현재 동작**: "겹침 N건 · 유의", "겹침 없음 · 양호", "향료 · 25종 주의" 문구 표출.
2. **혼란 유발 사유**: 규칙 1.1 및 1.4 위반. 성분이 겹친다고 해서 피부에 '유의'하거나 '위험'한 것이 아니며, 겹치지 않는다고 '양호'한 것이 아님.
3. **권장 조치**: "성분 겹침 N건", "성분 겹침 없음", "식약처 고시 알레르기 성분 N종"으로 사실 중심(Fact-based) 카피로 전면 수정.
4. **관련 파일**: `frontend/features/home/home.html` (L63-L86)

### 7.3 검색 페이지의 Body Visibility Hidden 스크립트 리다이렉트
1. **현재 동작**: 클라이언트에서 인라인 스크립트로 `location.replace` 수행.
2. **혼란 유발 사유**: 페이지 로드 시 하얀 플래시 발생 및 브라우저 히스토리 꼬임.
3. **권장 조치**: 백엔드 라우터(`backend/features/products/pages.py`)에서 `/search` 진입 시 바로 `RedirectResponse('/search?purpose=vanity&view=all', status_code=302)`로 처리하고 클라이언트 트릭 제거.
4. **관련 파일**: `frontend/features/products/search.html` (L12)

### 7.4 프로필 수정의 "건너뛰기" 링크 대상 오류
1. **현재 동작**: "건너뛰기" 버튼 클릭 시 `/vanity`로 이동.
2. **혼란 유발 사유**: 마이페이지(`/me`)에서 프로필을 수정하려던 사용자가 화장대로 튕겨나감.
3. **권장 조치**: `<a href="/me" class="btn btn-secondary">건너뛰기</a>`로 경로 수정.
4. **관련 파일**: `frontend/features/profile/profile.html` (L162)

---

## 8. Conflicts with Existing Product Policies (기존 제품 정책과의 충돌)

| 문서 / 영역 | 현재 기술 내용 | 충돌 내용 및 영향 | 권장 해결 방안 |
|---|---|---|---|
| `docs/planning/02_screen-design.md` (7-1절) | "하단 4개 탭 (홈, 화장대, 분석, 마이)" | 현재 구현 및 이번 과업 제약은 '탐색'을 포함한 **5개 탭**임. 기획서 개정이 누락됨. | 기획 문서를 5개 탭 사양으로 동기화 갱신 승인 필요 |
| `docs/planning/01_mvp-scope.md` | 피부 일기/다이어리 기능은 MVP 제외 대상 | `home.html`에 "오늘의 다이어리" 위젯이 들어가 있어 범위 충돌 발생 | `home.html`에서 다이어리 섹션 제거 또는 중립 루틴 뷰로 개편 |
| `docs/01_공통규칙.md` (규칙 1.1, 1.4) | 성분 안전/위험 판단 금지, 중복≠위험 | `home.html`의 "유의/양호/주의" 카피가 공통규칙을 정면 위반 | 팩트 중심 표현("중복 N건")으로 UI 텍스트 전면 교체 |
| `docs/planning/08_home-tab-restructure.md` | 홈 화면을 루틴 요약과 분석 진입점으로 구조화 | 실제 구현에 미구현 캘린더가 공간을 과점하여 핵심 CTA 가시성 저해 | 08번 문서의 본래 목적대로 홈 화면 레이아웃 상단 재정렬 |

---

## 9. Prioritized Improvement Recommendations (우선순위별 개선 권고사항)

우선순위 정의:
- **P0**: 기능적 오류, 오해를 부르는 허위/더미 정보, 핵심 정책 위반, 심각한 사용성 결함
- **P1**: 중요한 사용성, 반응형 깨짐, 가독성 개선 및 네비게이션 흐름 정합성 확보
- **P2**: 시각적 완성도, 여백/타이포그래피 미세 조정, 코드 품질(인라인 스타일 정리)
- **Later**: 별도 PM 승인이 필요한 신규 기능 제안

| Screen | File path | Finding | Evidence | Priority | Recommendation | Scope |
|---|---|---|---|---|---|---|
| 홈 (Home) | `frontend/features/home/home.html` | "오늘의 다이어리" 캘린더 위젯이 `/me`로만 링크되는 더미 UI 상태임 | L120-L179 (`calendar-day` 및 `기록하기` 버튼이 `href="/me"`로 하드코딩) | **P0** | 다이어리 더미 섹션을 제거하고, 사용자의 현재 등록된 화장대 루틴 요약 및 성분 분석 바로가기 CTA를 전면에 배치 | Existing MVP improvement |
| 홈 (Home) | `frontend/features/home/home.html` | 루틴 대시보드에 위험/안전 단정 카피("유의", "양호", "25종 주의") 사용 | L63-L86 (`겹침 N건 · 유의`, `향료 · 25종 주의`) | **P0** | 공통규칙 1.1/1.4에 맞추어 `성분 겹침 N건`, `알레르기 유발 고시 성분 N종` 등 객관적 팩트 표기로 수정 | Existing MVP improvement |
| 공통 레이아웃 (Navigation) | `frontend/assets/css/app.css` | 5탭 체제임에도 하단 탭 폭이 `width: 25%`로 고정되어 레이아웃 계산 불안정 | L794-L795 (`width: 25%; max-width: 25%;`) | **P1** | `.tab-item`의 너비를 `flex: 1; max-width: none;`으로 변경하여 5개 탭이 균등 분할되도록 수정 | Existing MVP improvement |
| 제품/성분 상세 및 검색 | `frontend/features/products/detail.html`, `frontend/features/ingredients/search.html`, `detail.html` | 제품 상세 및 성분 검색 화면 진입 시 하단 활성 탭이 `home`으로 오표기됨 | `detail.html` L4, `ingredients/search.html` L7 (`{% set active_tab = 'home' %}`) | **P1** | 탐색 하위 화면이므로 `{% set active_tab = 'explore' %}`로 변경하여 사용자 길찾기 컨텍스트 일치 | Existing MVP improvement |
| 프로필 수정 (Profile) | `frontend/features/profile/profile.html` | 프로필 수정 취소/건너뛰기 버튼이 `/me`가 아닌 `/vanity`로 잘못 링크됨 | L162 (`<a href="/vanity" class="btn btn-secondary">건너뛰기</a>`) | **P1** | `<a href="/me" class="btn btn-secondary">건너뛰기</a>`로 변경하여 마이페이지 복귀 동선 보장 | Existing MVP improvement |
| 탐색/검색 (Search) | `frontend/features/products/search.html` | 빈 쿼리 진입 시 `body visibility: hidden` 스크립트로 깜빡임 유발 | L12 (`<style>body { visibility: hidden; }</style>`) | **P1** | 프론트엔드 숨김 트릭 제거 및 백엔드 라우터 302 리다이렉트로 이전 | Existing MVP improvement |
| 탐색 그리드 (Explore) | `frontend/features/products/search.html` | 탐색 모드 목록 카드에서 바로 비교함에 담는 액션 버튼 누락 | L307-L312 (`+ 화장대에 추가` 버튼만 렌더링됨) | **P1** | 제품 카드에 `+ 비교 담기` 버튼을 병기하여 비교 분석 진입 편의성 향상 | Existing MVP improvement |
| 비교 분석 (Compare) | `frontend/features/analysis/compare.html` | 비교 테이블 최소 너비(420px)로 인해 360~390px 뷰포트에서 가로 스크롤 강제 및 성분명 줄바꿈 왜곡 | `comparison_cards.css` L15 (`min-width: 420px;`) | **P1** | 360px 모바일 화면에 맞춰 카드 비교 토글 뷰를 제공하거나 컬럼 너비 비율 최적화 및 상단 고정 헤더 적용 | Existing MVP improvement |
| 탈퇴 확인 모달 (Confirm) | `frontend/common/components/confirm.html` | 탭바 가림 변수명 불일치로 탈퇴 확인 시 하단 탭바가 노출될 위험 존재 | L5 (`hide_bottom_tabs`) vs `base.html` L82 (`show_bottom_tab`) | **P1** | 변수 명칭을 `show_bottom_tab = false`로 일원화 | Existing MVP improvement |
| 제품 검색 (Search) | `frontend/features/products/search.html` | 수십 개의 인라인 스타일 선언으로 디자인 토큰 분리 및 유지보수 저해 | L161-L255 (`style="font-size: 1.1rem; ..."` 다수) | **P2** | `app.css` 및 유틸리티 클래스로 스타일 추출 및 표준화 | Existing MVP improvement |
| 성분 상세 (Ingredient) | `frontend/features/ingredients/detail.html` | 성분 배합 목적 및 배제 주의 성분 태그 칩의 터치 타깃 협소(높이 30px 이하) | `app.css` L420-L450 (`.tag-chip`, `.synonym-chip`) | **P2** | 모바일 터치 접근성 확보를 위해 패딩 확장 및 최소 터치 타깃 44px 권장 규격 충족 | Existing MVP improvement |
| 분석 결과 (Result) | `frontend/features/analysis/result.html` | 전성분 목록이 50개 이상인 고함량 제품 비교 시 페이지 스크롤이 과도하게 길어짐 | L180-L240 (전체 전성분 단순 반복 출력) | **P2** | 상위 10개 성분 우선 노출 및 "전성분 전체 펼쳐보기" 아코디언 인터랙션 적용 | Existing MVP improvement |
| 다이어리/캘린더 기능 | `frontend/features/home/home.html` | 일자별 피부 변화 다이어리 기록 기능 신규 구축 | MVP 범위 제외 및 금지 제약 | **Later** | 향후 정식 기획 승인 및 DB/API 스펙 설계 후 개발 검토 (현재는 도입 금지) | Future proposal |

---

## 10. Recommended Implementation Sequence (권장 구현 순서)

Phase 2(개선 적용 단계) 착수 시 권장되는 작업 순서는 다음과 같습니다.

### Step 1: 기획 문서 동기화 및 PM 합의 (문서 정비)
1. `docs/planning/02_screen-design.md`의 하단 4탭 표기를 5탭(홈, 탐색, 화장대, 성분 분석, 마이 아카이브)으로 공식 갱신.
2. 홈 화면 캘린더 위젯 제거 및 루틴 요약 화면 개편안 승인.

### Step 2: 네비게이션 및 라우팅 정합성 수정 (P0 / P1 기초)
1. `frontend/assets/css/app.css`의 `.tab-item` 폭을 `width: 25%`에서 `flex: 1` 기반으로 수정하여 5개 탭 반응형 레이아웃 정상화.
2. `detail.html`, `ingredients/search.html`, `ingredients/detail.html`의 `active_tab`을 `explore`로 수정.
3. `profile.html`의 건너뛰기 링크를 `/vanity`에서 `/me`로 수정.
4. `confirm.html`의 하단 탭 숨김 플래그 동기화.

### Step 3: 홈 화면 위반 요소 및 더미 UI 정비 (P0)
1. `home.html`의 미구현 "오늘의 다이어리" 캘린더 블록 제거.
2. "유의 / 양호 / 주의" 단정적 표현을 `01_공통규칙.md` 준수 객관적 팩트 카피로 전면 교체.
3. 상단 헤더와 메인 히어로 카드 간 여백을 정돈하여 스크롤 없이도 핵심 루틴 요약 카드가 모바일 한 화면에 들어오도록 조정.

### Step 4: 탐색/검색 화면 깜빡임 제거 및 액션 보강 (P1)
1. `search.html`의 `visibility: hidden` 스크립트 리다이렉트를 백엔드 HTTP 302 리다이렉트로 변경.
2. 탐색 목록 카드에 "+ 비교 담기" 보조 액션 버튼 추가.
3. 인라인 스타일을 `app.css` 디자인 토큰 클래스로 리팩터링.

### Step 5: 모바일 반응형(360px) 및 비교 화면 최적화 (P1 / P2)
1. `compare.html` 테이블의 최소 너비 강제(`420px`)를 반응형 flex/grid로 완화하고, 상단 고정 헤더(`sticky top`)를 보강하여 긴 스크롤에서도 제품 대조 식별 유지.
2. 성분 목록 상세 아코디언(더보기) 기능 도입.
3. 소형 태그 칩의 터치 패딩 확대.

---

**보고서 작성 완료 확인**:  
본 보고서는 실제 코드베이스 분석에 기반하여 작성되었으며, 소스 코드 및 기획 문서를 일체 변경하지 않은 채 제출됩니다.
