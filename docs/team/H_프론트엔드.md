# H — 프론트엔드 · PM

> 이 문서는 **H만** 고칩니다. 공통 규칙은 [팀 작업 방식](../00_팀작업방식.md)에 있습니다.
> 역할: **PM(기획 총괄) & 프론트엔드** · 브랜치: `feature/work_H` · 고치는 폴더: `frontend/` · 내가 원본인 문서: [화면설계서](../planning/02_screen-design.md)

---

## 1. 내가 만드는 것

사용자가 보는 **화면**(HTML 템플릿, CSS, 꼭 필요할 때만 작은 JS)입니다.

- 화면 주소(`/vanity` 등)와 화면에 넣을 데이터는 **M이 백엔드(`pages.py`)에서** 만듭니다. 나는 그 데이터를 받아 보여 주는 템플릿을 만듭니다.
- 템플릿에서 쓰는 값의 이름은 [API 명세서](../02_api-spec.md)의 응답 모양 그대로입니다.
- API가 아직 없으면 **가짜 데이터로 화면부터** 만들고, 템플릿에 "가짜 데이터" 주석을 남깁니다.
- 화면 규칙: [공통규칙](../01_공통규칙.md) 4장 (모바일 1열, 제품 카드·판정 배지는 `_macros.html`만 씀, 쓰지 않는 표현 1.4)

---

## 2. 할 일 카드 (마감 12/15, 위에서부터)

> 🔗 = 다른 사람 일이 끝나야 시작. 끝난 줄은 `[x]`.

**완료된 것**
- [x] 처음 설정 (팀 작업 방식 3장 1번)
- [x] M-2 로고·심볼 파일 위치 확인 (12-11)

**지금 할 수 있는 것 (우선순위 순)**
- [x] 공통 틀과 부품: `frontend/assets/css/app.css` 색상 변수 세팅 및 `frontend/base.html` 다듬기, `frontend/common/_macros.html`(제품 카드·판정 배지)
- [x] 템플릿 4개 제작 (M-4):
  - [x] S-00 시작: `frontend/features/profile/start.html`
  - [x] S-00-1 프로필: `frontend/features/profile/profile.html`
  - [x] 확인 화면: `frontend/common/components/confirm.html`
  - [x] S-00-2 개인정보 처리방침: `frontend/features/profile/privacy.html`
- [x] S-01 내 화장대: `frontend/features/vanity/vanity.html` (M-3, 루틴 3개, 보유 제품, 선택 삭제)
- [x] 공통 오류 화면: `frontend/common/components/error.html` (7-5)
- [x] 화면설계서 확인: 스타일 가이드(9장) 확인 및 피그마 초안3 반영 (M-3)

**후속 화면 구현 (12-11)**
- [x] S-01-1 검색·추가: `frontend/features/products/search.html`, 넣을 루틴 고르기 `frontend/features/vanity/add.html`
- [x] 통합 분석 진입(루틴 선택): `frontend/features/analysis/home.html` (`/analysis`)
- [x] S-02 통합 분석 #1 결과: `frontend/features/analysis/result.html` (기능성 중복·교체 분석은 준비 중)
- [x] S-03, S-03-1 제품 간 비교: 검색 화면 재사용 + `frontend/features/analysis/compare.html`, 공통 표 `frontend/common/components/comparison_table.html`
- [x] 내 정보 메뉴 `frontend/features/profile/me.html` (`/me`)와 하위 내 프로필(`/profile`) 분리
- [x] 하단 4개 탭(화장대·통합 분석·제품 간 비교·내 정보), 흰색 상단, 시작 화면 기반 공통 스타일 및 화면설계서 v2.5 반영
- [x] 브라우저에서 모바일 프로필·검색, PC 검색·상단 메뉴와 검색 조건 유지·드롭다운 닫기를 확인
- [ ] 실제 휴대폰 키보드·기기별 안전 영역·전체 운영 환경 검수 (브라우저 화면 크기 변경만으로 완료 처리하지 않음)
- [x] 중복 제목·장식용 영문/번호·분석 그라데이션 정리, 최종 검색 드롭다운과 모바일 심볼/제목/내 정보 한 줄을 화면설계서 v3.1에 반영
- [x] 남은 템플릿 인라인 스타일·CSS 정리 범위 검토 (8개 템플릿 인라인 스타일 제거 및 app.css 공통/컴포넌트 클래스화 완료)

**회원·비회원 정책 및 In-place Upgrade 반영 (12-12)**
- [x] 회원·비회원 차별화 정책 반영 (비회원 화장대/분석/비교 전면 보장, 피부 프로필 회원 전용 Should 전환, 온보딩 완료 시 `/vanity` 직행)
- [x] In-place Upgrade 기반 소셜 로그인 및 회원 승격 (`user_id` 및 하위 데이터 100% 보존)
- [x] 마이아카이브(`/me`) 3-State 프로필 카드 및 로그인 안내 화면(`login_guide.html`) 제작
- [x] 기준 문서 4종 동기화(화면설계서 v3.7, API 명세서 v1.9, 공통규칙, MVP 범위) 및 산출물 보고서 작성 ([회원관리_회원비회원정책반영_v1.0.md](회원관리_회원비회원정책반영_v1.0.md))

**분석 규칙 결정, 이름 통일 및 오일류 4줄 반영 (12-13, M-12·M-15)**
- [x] `docs/planning/05_analysis-rule-comparison.md` 5장 결정 기록 H 칸 4개 👍 찬성 기록 (M 의견과 동일)
- [x] M-12 이름 통일: 탭은 '통합 분석', 기능은 '루틴 분석 #1·#2·#3'과 '제품 간 비교'로 화면설계서 및 프론트엔드 템플릿 전면 반영
- [x] M-15 오일류 4줄: 비교 표(`comparison_table.html`) 및 제품 상세(`detail.html`)에 오일류 4줄(오일/유지, 에센셜 오일, 실리콘, 가용화제) 표시 및 화면설계서 동기화

**루틴 분석 결과 새 기준, 교체 분석 구현 및 화면설계서 정리 (12-13, M-9·M-11·M-16·M-17·M-18)**
- [x] M-18 화면설계서 정리: `<!-- 충돌확인필요 -->` 태그 2곳 제거, 상단 문서 버전 v4.0 동기화
- [x] M-16 루틴 분석 결과 화면 새 기준 반영: `frontend/features/analysis/result.html` 겹치는 기능성 맨 위 배치, 공통 성분 전체 `<details>` 접기, 결과 문구 4종 및 구버전(0.1.0) 안내 처리, 화면설계서 S-02 동기화
- [x] M-17 루틴 분석 #2·#3 화면 구현: 교체할 제품 고르기 `frontend/features/analysis/replace.html` 신설, 검색 카드 `이 제품으로 바꿔 분석하기` 버튼, 루틴 분석 홈 카드에 `바꿔서 분석하기` 링크 추가, 결과 화면 #2·#3(#3 비교 표 연동) 구현, 화면설계서 S-02-1 Must(M10) 동기화
- [x] M-9·M-11 점검 및 완료: 비교 표 오일류 4줄/향료 원문/전성분 🟣·🟡 하이라이트 및 범례 표기, 제품 상세 향료 표기 문구("향료 표기 없음" 등) 및 화면설계서 동기화 재확인

**제품 검색 UX 및 모바일 2열 쇼핑 그리드 개선 (12-14)**
- [x] 검색 4가지 상태(초기, 자동완성, 결과, 빈 상태) 및 검색어 즉시 삭제(X) 버튼
- [x] 검색창 하단 가로 스크롤 카테고리 칩 바 (선택 시 쿼리/자동완성 즉시 필터링)
- [x] 모바일 2열 쇼핑 그리드 (`repeat(2, minmax(0, 1fr))`) 및 여백 없는 비율 유지 사진(`contain`/흰색 배경)
- [x] 제자리 "+ 화장대에 추가" 비동기 처리 및 토스트 알림, 비교 바구니 단일화
- [x] 산출물 보고서 작성 (`frontend/docs/제품검색_모바일UX개선_v1.0.md`) 및 화면설계서 v4.3 동기화

**태그 B(원료적 효능) 표시 결정 (12-14, H-9)**
- [x] `docs/planning/06_tag-b-display.md` 5장 결정 기록 H 칸 4개 모두 👍 찬성 기록 (M 의견과 동일) 및 백엔드 요청(H-9) 등록

**성분 아카이브 S-09·S-10 최종 보완 및 점검 (12-15)**
- [x] 성분 정의와 배합목적 분리 (`kcia_definition` 성분 기본정보 '기원 및 정의' 행 이동, 배합목적 순수성 보장)
- [x] 트랙 A 식약처 보고 기능성 영역 내 추정(`is_estimated`) 정보 법적 고지 안내 문구 추가
- [x] 식약처 기능성 정보 검증 상태(`is_verified`) 전수 점검 완료 (1,423건 100% verified 확인)
- [x] Git 변경 이력 점검, 단위 테스트 2건 추가 및 전체 225개 테스트 통과 검증

**홈 화면 UI/UX 개선 및 배경/카드 반전, 플로팅 탑 버튼 구현 (12-15)**
- [x] 전체 배경 흰색(#FFFFFF) 통일 및 주요 카드/박스 연회색(#FAFAF9) 반전
- [x] 홈 검색창 슬림화(42px), 우측 검색 아이콘 배치 및 상단 밀착
- [x] 불필요한 여백/빈 공간 최적화 (상단 패딩, 섹션 간격 22px, 배너/푸터 여백)
- [x] 스크롤 200px 감지 플로팅 탑(Scroll-to-Top) 버튼 구현, 누를 때(:active)만 파란색 피드백 및 포커스 해제 처리
- [x] 홈 탭 QA 개선 (HOME-07 제품 카드 중복 테두리 제거, HOME-03/09 실시간 자동완성 패널 추가, HOME-04 스크롤 방향 하단 탭 숨김/노출)

**제품 탐색(S-01-1) UI/UX 고도화 및 피그마 레퍼런스 일치화 (12-15)**
- [x] 상단 헤더: 뒤로가기(←), '제품 탐색' 타이틀, 홈 아이콘(`header-home`) 배치 및 탐색 모드 하단 탭바 정리
- [x] 접이식 성분 검색 결과: `#F4F6FC` 톤 컨테이너, '성분 더 보기 →' / '성분 접기 ↑' 토글 컨트롤 및 동의어 필 칩
- [x] 2열 무테 제품 그리드: `#EDF2FE` 배경 이미지 래퍼, 볼드 블루 가격 표시, '+ 화장대 추가' / '✓ 추가됨' 상태 스타일링
- [x] 자동완성 및 초기 화면 개선: 브랜드 제거 단일 제품명 1열 리스트화, 드롭다운 오버레이(A안 플로팅 레이어) 적용, 최근 검색어 칩 세로폭 축소(4px 10px) 및 인기 성분/제품 랭킹 간격(gap: 10px) 최적화
- [x] 검색 빈 상태 정책 개선: 자동완성 타이핑 시 일치 항목 있을 때만 드롭다운 노출(0건 시 드롭다운 닫힘), 검색어 제출(Enter/클릭) 시 검색 결과 페이지 본문에서 등록되지 않은 제품 Empty State 안내
- [x] 최근 검색어 칩 스타일 및 카테고리 필터 위치 개편: 탐색 검색창 상단 카테고리 바 숨김 처리, 최근 검색어 영역 상단 배치 및 모서리 둥글기·보더 스타일(카테고리 칩형, height 32px, border-radius 20px) 통일
- [x] 검색 상단 중앙 알약형 세그먼트 탭(Pill Tab) 및 모드 분리 구현:
  - 검색창에 진입한 초기 상태(`not (q or category)`)에서만 상단 중앙에 컴팩트 알약 탭(`[제품·브랜드]` / `[성분]`) 노출 (검색 결과 화면에서는 불필요한 노출 제거)
  - 알약 탭의 전체 컨테이너 및 활성화 원 크기 슬림화 축소(`height: 30px`, 버튼 `26px`, 폰트 `12px`)
  - 로딩창 심볼 컬러 시스템 연동: 제품·브랜드 탭 활성화 시 왼쪽 심볼 핑크(`--brand-pink: #FFA3A1`), 성분 탭 활성화 시 오른쪽 심볼 블루(`--brand-blue: #769FE5`)로 감각적 색상 구분
  - 탭 선택에 따른 검색창 플레이스홀더 동적 변경 (제품명/브랜드 ↔ 성분명/영문명/효능)
  - 랭킹 섹션 분리: 제품·브랜드 탭 선택 시 '실시간 인기 제품 TOP 10'(1열 와이드 뷰), 성분 탭 선택 시 '테마별 성분 둘러보기 칩(알레르기 25종/진정/미백 등)' + '실시간 인기 성분 TOP 10' 노출
- [x] 검색 결과 화면에서 검색창 재클릭 시 초기 검색 뷰 복귀 인터랙션 통일: 제품 탐색/화장대/비교 검색 화면 및 성분 아카이브 검색 결과 화면에서 검색 입력창 클릭 시 즉시 초기 검색 화면으로 복귀하도록 리셋 핸들러 추가
- [x] 검색 결과 화면에서 검색창 재클릭 시 초기 검색 뷰 복귀 인터랙션 통일: 제품 탐색/화장대/비교 검색 화면 및 성분 아카이브 검색 결과 화면에서 검색 입력창 클릭 시 즉시 초기 검색 화면으로 복귀하도록 리셋 핸들러 추가
- [x] 탐색 화면 타이틀 워딩 '제품 탐색' -> '검색'으로 변경 및 테스트 동기화
- [x] 올리브영 스타일 1줄 sticky 필터·정렬 칩 바 구현 및 탐색/검색 연동 (12-20):
  - [x] 탐색 기본 화면(`/explore`) 및 검색결과 화면(`/search?purpose=explore`) 1줄 sticky 필터·정렬 칩 바 신설
  - [x] 검색창 타이핑/포커스 시 칩 바 숨김 처리 및 기존 중복 `explore-category-tabs` 통합
  - [x] `position: sticky; top: 0; height: 44px; z-index: 20` 100% 불투명 배경(#FFFFFF) 및 하단 구분선(#ECEEF2) 적용 (뒤 카드 비침 방지)
  - [x] 1줄 가로 스크롤(overflow-x: auto, 스크롤바 숨김, 양끝 패딩 16px) 및 모바일 360~390px 뷰포트 최적화
  - [x] 칩 구성: 정렬 바텀시트 칩([기본순 ▾] 등), 카테고리 칩([토너], [세럼·앰플], [크림], [선케어], [클렌징]), 기능성 칩([미백], [주름개선], [자외선차단]), 알레르기 유발성분 배제 칩([알레르기 안심])
  - [x] 활성 칩 하이라이트, URL 쿼리스트링 동기화, AND 복합 필터링 및 0건 시 빈 상태 안내 + [필터 초기화] 버튼 구현
  - [x] 하단 탭바 자동 숨김 및 이브 플로팅 위젯 충돌 방지 검증
- [x] 전체 페이지 공통 간격 토큰(6종) 통일 및 UI/UX 규칙 영구 문서화 (12-20):
  - [x] 홈·탐색·검색·화장대·분석·마이 아카이브 6대 고정 간격 토큰(`--page-px: 16px`, `--header-h: 56px`, `--space-section: 24px`, `--space-block: 12px`, `--space-tight: 4px`, `--space-card: 16px`, `--gap-card: 12px`) `:root` 정의 및 일괄 적용
  - [x] 탐색 ↔ 검색창 100% 일치 규격(높이 44px, border-radius 999px, 좌우 여백/패딩) 및 홈 헤더 🔍 아이콘 신설, 탐색 중복 돋보기 제거
  - [x] 검색 뒤로가기 `history.back()` 및 내부 탐색 fallback 버그 수정
  - [x] 향후 신규/변경 UI/UX에 대한 단일 고정 토큰 준수 원칙 규칙 문서화 (`CLAUDE.md`, `docs/01_공통규칙.md`, `docs/planning/02_screen-design.md`)
  - [x] 스크롤 시 탭바 숨김 연동 이브 플로팅 구슬 및 툴팁 완전 퇴장(`translateY` + `opacity: 0`) 모바일 UI 최적화
  - [x] 산출물 보고서 작성: [`frontend/docs/UI간격_단일고정토큰통일및디자인시스템규칙반영_v1.0.md`](../../frontend/docs/UI간격_단일고정토큰통일및디자인시스템규칙반영_v1.0.md)
- [x] 회귀 테스트 검증 완료 (전체 518개 중 517 통과, 1 스킵)


---

## 3. 화면설계서를 고칠 때

나는 화면설계서의 **원본 관리자**입니다. 화면을 만들다 다듬을 곳이 생기면 고칩니다.

| 바뀌는 것 | 할 일 |
|---|---|
| 글자, 색, 배치만 바뀜 | 화면설계서 고치기 + 작업 기록 |
| **새 데이터나 새 동작이 필요함** (버튼이 새로 생김, 정렬, 새 입력칸 등) | 화면설계서 고치기 + **요청함에 M에게** 적기 → M이 API 명세서에 넣고 만듦 |
| 12/15 범위가 바뀌거나 정책이 바뀜 | 고치기 전에 요청함으로 M에게 → 결정표에서 팀이 정함 |

- 화면설계서를 고치면 맨 아래 변경 이력에 한 줄 적고, 버전을 올립니다 (v1.3 → v1.4).

---

## 3-1. AI/IDE 결과 파일 작성 규칙 (H 전용)

IDE(AI)가 H의 분석 또는 작업 결과를 문서 파일로 작성할 때 아래 규칙을 적용합니다:
- **저장 위치**: `frontend/docs/` (H 담당 영역인 프론트엔드 문서 폴더에 저장하며, `docs/team/`에 저장하지 않음)
- **파일 형식**: Markdown (`.md`)
- **파일명**: `작업영역_작업내용_버전.md` (예: `온보딩_비회원프로필정책검토_v1.0.md`)
- **상단 메타데이터**: 작업 목적과 분석 일자 기록
- **필수 구분 항목**:
  1. 확정 사항
  2. 현재 구현
  3. 문제점
  4. 제안 사항
- **코드 변경 여부 명시**: 실제 코드 수정 수반 여부 필수 기재
- **수정 대상 및 내용**: 수정한 파일 경로와 변경 내용 상세 기록
- **미검증 사항 표시**: 검증하지 못한 사항은 별도로 명확히 표시

---

## 3-2. Git 푸시 및 PR 생성 규칙 (H 전용)

- **푸시와 PR 동시 진행**: H가 AI에게 "푸시해줘" 또는 작업 업로드를 요청하면, `origin/feature/work_H`로 푸시함과 동시에 **`develop` 브랜치를 향한 Pull Request(PR) 생성까지 항상 한 번에 이어서 진행**합니다 (이미 열려 있는 PR이 없을 경우 `gh pr create` 자동 실행).

---

## 4. 예시 프롬프트

```
docs/01_공통규칙.md를 따라서 해 줘. 나는 H, 프론트엔드야.
할 일: S-01 내 화장대 화면 템플릿 (frontend/features/vanity/vanity.html)
근거: 화면설계서 8-4 (S-01 배치·버튼·빈 상태), 7장 공통 틀, API 명세서 4-3 응답 모양
API가 아직 없으면 가짜 데이터로 보여주고 주석으로 표시해 줘.
화면에는 한글 문구만 보여 줘. 값 이름·코드·주소·①② 번호·🔶 같은 개발 메모는 화면에 쓰지 마 (화면설계서 8장 "화면에 보이는 것 / 안 보이는 것").
먼저 화면 구성을 쉽게 설명해 주고, 내가 OK하면 시작해 줘. 커밋은 하지 마.
```

```
화면설계서 S-01에 [정렬 버튼]을 추가하고 싶어.
화면만 바뀌는 건지, 백엔드(API)도 바뀌어야 하는지 알려 주고,
백엔드가 필요하면 내 문서 요청함에 M에게 보낼 요청을 적어 줘.
```

---

## 5. 요청함 (내가 다른 사람에게 보낸 요청)

| 번호 | 날짜 | 받는 사람 | 요청 | 상태 |
|---|---|---|---|---|
| H-10 | 12-15 | J, M | product 테이블 및 products.csv에 기획/프로모션 수식어가 제거된 순수 상품명(clean_name) 컬럼 추가 및 데이터 적재 요청 | 끝남 |
| H-9 | 12-14 | M | 태그 B 표시 결정(planning/06) 5장 결정 기록 H 4개 모두 👍 찬성 완료 공유 및 M 확인 요청 | 끝남 |
| H-8 | 12-14 | M | 홈 화면 성분 아카이브 연동을 위한 성분 조회 라우트(GET /ingredients, GET /ingredients/{id}) 신설 및 홈 템플릿 context 연계 요청 | 끝남 |
| H-7 | 12-13 | J, M | 태그 B(J-3) PM 검토 결과 공유: MVP 내 실제 태그 노출 보류 및 기존 '준비 중' 유지, 루틴 분석 미포함 (J 신규 매핑 보류, M API 보류 유지) | 끝남 |
| H-6 | 12-13 | M | 홈 화면 신설 및 하단 내비게이션 개편에 따른 백엔드 API/라우트 변경 요청 (GET /home, GET /products/{product_id}, 첫 진입/온보딩 /home 리다이렉트, 검색 purpose=explore 지원) | 끝남 |
| H-5 | 12-12 | J | 회원·비회원 정책 변경에 따른 데이터 스키마 및 시드 규격 영향 없음(변경사항 0건) 공유 | 끝남 |
| H-4 | 12-12 | M | 회원·비회원 차별화 정책 및 In-place Upgrade 구현(auth 라우터, 프로필 회원 전용화, 테스트 보강) 검토 요청 | 끝남 |
| H-3 | 12-12 | M | 화면설계서 v3.6 반영에 따른 공통규칙(4.3·부록 A) 및 API 명세서(5장)의 S-00 온보딩 2단계 분리 플로우 설명 동기화 요청 | 끝남 |
| H-2 | 12-12 | M | M-7(동의 체크박스 2종 및 처리방침 ⑤ 쿠키 추가) 반영 완료 확인 및 M-7 상태 '끝남' 갱신 요청 | 끝남 |
| H-1 | 12-11 | M | 화면설계서 v3.3·API 명세서 v1.8·공통규칙의 화면 연결 기록 확인 및 추가된 분석·비교 서버 코드 검토 (문서 동기화 완료) | 끝남 |

### H-10 자세히

1. **배경 및 필요성**:
   - 현재 `product` 테이블 및 `data/seed/products.csv`의 `product_name` 컬럼에는 `[단독기획]`, `[1+1 기획]`, `(증정)` 등 쇼핑몰 프로모션/기획 수식어가 함께 포함되어 있습니다.
   - 제품 검색 실시간 자동완성 및 검색 결과 UI에서 순수 제품명을 깔끔하게 노출하고, 향후 정밀한 상품명 매칭 검색을 지원하기 위해 프로모션 문구가 정제된 순수 상품명(`clean_name`) 컬럼 신설을 요청합니다.

2. **J (데이터 담당자) 요청 사항**:
   - `data/seed/products.csv`에 `clean_name` 컬럼 추가 및 기존 `product_name`에서 `[단독기획]`, `1+1`, `기획세트` 등의 수식어를 제거한 정제된 상품명 데이터 기입.
   - `docs/03_data-contract.md` 2장 `products.csv` 컬럼 정의에 `clean_name` (텍스트, 필수/선택 여부 및 규칙) 명시.

3. **M (백엔드 담당자) 요청 사항**:
   - `backend/common/schema.sql`의 `product` 테이블에 `clean_name TEXT` 컬럼 추가 및 인덱스(`CREATE INDEX IF NOT EXISTS idx_product_clean_name ON product(clean_name);`) 생성.
   - `data/scripts/check_seed.py` 및 `data/scripts/build_db.py`에 `clean_name` 컬럼 검증 및 DB 삽입 로직 매핑.
   - `docs/02_api-spec.md` 제품 검색/상세 API 응답 스키마에 `clean_name` 필드 추가 반영.

4. **추천 작업 순서 및 명령어**:
   ```bash
   # 1. products.csv에 clean_name 컬럼 추가 및 데이터 정제 작업
   # 2. 시드 데이터 검증
   .\.venv\Scripts\python data/scripts/check_seed.py

   # 3. schema.sql 수정 후 DB 리빌드
   .\.venv\Scripts\python data/scripts/build_db.py

   # 4. 전체 회귀 테스트 실행
   .\.venv\Scripts\python -m pytest
   ```

### H-9 자세히

1. **태그 B(원료적 효능) 표시 결정(planning/06) 5장 결정 기록 H 찬성(👍) 완료:**
   - `docs/planning/06_tag-b-display.md` 5장 결정 기록의 4개 질문에 대해 H(프론트엔드/PM) 의견으로 모두 **👍 찬성**을 기록했습니다.
     - **1번 (어디에 보여 줄까요?)**: 👍 제품 상세·제품 간 비교 표 "준비 중" 자리에 표시 (3명 모두 찬성으로 결정 확정).
     - **2번 (루틴 분석에서도 태그 B 겹침을 셀까요?)**: 👍 안 셈 (보습 성분 75% 분포에 따른 과도한 겹침 알림 방지 공감).
     - **3번 (검토 기준과 완료 시점)**: 👍 `verified`만 표시하는 M 제안에 찬성 (J님 검토 진행 지지).
     - **4번 (표시 문구)**: 👍 "○○ 관련 연구가 있는 성분" 및 "연구가 있는 성분이에요. 제품 효과를 뜻하지 않아요." 사실 중심 문구 찬성.
2. **백엔드(M) 요청 사항:**
   - 06 문서 관리자인 M님께서 5장 결정 현황(1번 항목 3명 합의 완료 등)을 확인해 주시고, 6장에 명시된 M 할 일(`general_tags` 채우기, API 명세서 3-3, 공통규칙 반영)을 준비해 주시기를 부탁드립니다.
   - 프론트엔드(H)는 J의 데이터 검토 및 M의 백엔드 API가 준비되는 대로 화면설계서 반영 및 제품 상세·비교 표 템플릿 연동을 진행할 예정입니다.

### H-8 자세히

1. **작업 개요 및 목적:**
   - 홈 화면(S-00-H) UX 개선 과정에서 기존 '성분 아카이브' 카드의 링크가 `/analysis`(통합 분석)로 잘못 연결되던 문제를 수정했습니다. 현재 프론트엔드에서는 허위 이동을 방지하기 위해 `연동 대기` 및 `성분 정보 준비 중` 상태로 안전 조치해 두었습니다.
   - 사용자가 홈에서 성분 정보를 탐색하고 상세 내용을 조회할 수 있도록 독립된 성분 조회 라우트/API 신설을 백엔드 M에게 정식 요청합니다.
2. **백엔드 M 요청 상세 사항:**
   - **`GET /ingredients` 페이지 라우트 신설**:
     - 식약처 고시 기능성 성분(미백, 주름, 자외선) 및 주의 성분(알레르기 유발 성분 등) 목록 및 검색/사전 뷰 지원.
   - **`GET /ingredients/{ingredient_id}` 페이지/API 신설**:
     - 성분 국문명(`name_ko`), 영문명(`name_en`), 배합 목적(`purpose`), 고시 기능성 여부(`functional_type`), 알레르기 유발 주의 성분 여부(`is_allergen`) 제공.
   - **홈 화면 템플릿 컨텍스트 연계**:
     - `home_pages.py`의 `home_page` context에 `featured_ingredients` (2~4건)를 전달하여 홈 화면 성분 아카이브 카드에 실제 성분 데이터를 바인딩할 수 있도록 확장.
3. **참고 문서:**
   - 프론트엔드 RCA 및 작업 보고서: [`frontend/docs/홈_UIUX개선및성분아카이브연동정리_v1.0.md`](../../frontend/docs/홈_UIUX개선및성분아카이브연동정리_v1.0.md)

### H-7 자세히

1. **태그 B(J-3) PM 검토 결과:**
   - 현재 PRD v5.6, 기존 API 명세서, MVP 고정 범위를 기준으로 검토한 결과, 이번 MVP에서는 트랙 B(원료적 효능 태그)의 실제 노출 및 분석 연동을 **보류**합니다.
   - 트랙 B는 성분별 판정 기준과 데이터 검증 방식이 확정되지 않았으므로 현재 정의된 태그 체계만으로 실제 효능 정보를 표시하지 않습니다 (영구 폐기가 아닌 MVP 기간 구현/노출 보류).
2. **담당자별 진행 방향:**
   - **프론트엔드(H)**: 제품 상세 및 제품 간 비교 표에서 기존의 "준비 중" UI를 그대로 유지합니다. 태그 B 관련 신규 프론트엔드 구현은 진행하지 않습니다.
   - **데이터(J)**: 기존 데이터 보관 상태를 유지하며, 신규 태그 매핑 작업은 진행하지 않습니다 (J-3 완료 처리 불필요, 보류 상태로 유지).
   - **백엔드(M)**: 기존 API 보류 정책(`general_tags` 및 `general_overlap`의 `null` 반환)을 유지하며, 루틴 분석에도 포함하지 않습니다. `docs/planning/06_tag-b-display.md`에 본 PM 결정 사항을 반영해 주시면 됩니다.
3. **다음 우선순위:**
   - 12/15 마감 대비 실제 모바일 기기/브라우저 환경 검수, Safe Area 및 키보드 동작 확인, 시연 시나리오 완결성에 집중합니다.

### H-6 자세히

1. **작업 개요 및 목적:**
   - PM 승인 사항에 따라 서비스 최초 진입 및 온보딩 완료 후 이동 위치를 기존 `/vanity`에서 `/home`으로 변경하고, 하단 내비게이션을 4개 탭(`홈 /home`, `내 화장대 /vanity`, `통합 분석 /analysis`, `마이 아카이브 /me`)으로 개편합니다.
   - 프론트엔드 템플릿(`home.html`, `detail.html`, `search.html`, `base.html` 등) 및 CSS 작업은 완료되었으며, 백엔드 라우트 및 핸들러 연동을 요청합니다. 상세 변경 요청서는 [`frontend/docs/홈_백엔드API변경요청서_v1.0.md`](../../frontend/docs/홈_백엔드API변경요청서_v1.0.md)를 참고해 주세요.
2. **백엔드 M 요청 상세 사항:**
   - **`GET /home` 페이지 라우트 신설**:
     - `require_user_id`를 적용하여 미동의 방문자는 `/`로 자동 리다이렉트(동의 절차 우회 차단).
     - `items`: `SUMMARY_COLUMNS` 기준 제품 목록(20~24건, 기본 정렬) 및 `vanity_product_ids`: 현재 사용자의 화장대 등록 제품 ID 세트 전달.
   - **`GET /products/{product_id}` 페이지 라우트 신설**:
     - `service.get_product_facts(db, product_id)` 및 `in_vanity: bool`을 `product` 객체로 `features/products/detail.html`에 전달.
     - 미등록 제품은 404(`PRODUCT_NOT_FOUND`) 처리.
   - **`GET /search`의 `purpose=explore` 허용**:
     - `backend/features/products/pages.py`의 `PURPOSES` 튜플에 `"explore"` 추가.
   - **첫 진입 및 온보딩 리다이렉트 갱신**:
     - `backend/features/profile/pages.py`: `GET /` 및 `POST /start`의 리다이렉트 대상을 `/home`으로 변경. (단, `POST /profile` 저장은 기존 `/vanity` 유지).
     - `backend/features/auth/service.py`: `DEFAULT_RETURN_TO = "/home"`, `SAFE_PATH_PREFIXES`에 `"/home"` 추가.
   - **테스트 단언문 갱신**: `tests/features/profile/test_start.py`의 location 단언문을 `"/home"`으로 갱신.

### H-5 자세히

1. **J 데이터 담당자 공유 사항:**
   - 이번 PM 승인 회원·비회원 기능 차별화 정책(비회원 핵심 기능 보장, 피부 프로필 회원 전용화) 및 In-place Upgrade 도입은 기존 DB 스키마(`schema.sql`)의 제약조건 범위 내에서 구현되었습니다.
   - 따라서 J님이 관리하시는 `data/seed/` 내 CSV 파일들(`products.csv`, `ingredients.csv`, `product_ingredients.csv`, `allergens.csv` 등) 및 `docs/03_data-contract.md`에 미치는 영향이나 추가 요구사항은 **전혀 없습니다 (변경사항 0건)**.
   - 기존에 계획된 성분 표준화 데이터 작업 일정대로 편하게 진행해 주시면 됩니다.

### H-4 자세히

1. **회원·비회원 차별화 정책 및 In-place Upgrade 구현 완료:**
   - 비회원의 핵심 기능(검색/추가, 화장대, 루틴, 통합 분석, 제품 비교) 접근 보장.
   - 피부 프로필(S-00-1)은 회원 전용(Should)으로 변경되었으며, 비회원 접근 시 로그인 유도(`/auth/login-guide`) 및 API 403(`MEMBER_ONLY`) 응답.
   - 비회원의 신규 가입 시 기존 `app_user` 레코드 자체를 회원으로 승격(`In-place Upgrade`)하여 `user_id`를 보존하고 화장대, 루틴, 피부 프로필, 동의 이력(`skin_concerns_agreed_at` 등)의 손실 없는 유지 구현.
   - 기존 회원의 로그인 시에는 기존 회원 계정으로 로그인 처리하며 비회원 임시 데이터는 병합하지 않고 격리 보존.
2. **코드 및 문서 동기화:**
   - 백엔드: `backend/common/auth.py`, `backend/common/errors.py`, `backend/features/auth/` (service, pages), `backend/features/profile/` (pages, routes), `main.py`
   - 프론트엔드: `frontend/features/profile/me.html` (3-State 카드, 로그아웃), `frontend/features/auth/login_guide.html`, `frontend/features/profile/start.html`
   - 문서: `docs/planning/01_mvp-scope.md`, `docs/01_공통규칙.md`, `docs/02_api-spec.md`, `docs/planning/02_screen-design.md` (v3.7)
   - 테스트: 전체 121개 테스트 통과 (`pytest`)
3. **산출물 문서 보관 폴더 변경:**
   - H의 분석 및 작업 산출물은 `frontend/docs/` 폴더에 생성 및 보관됩니다 (`docs/team/`에 두지 않음). 관련 보고서는 [`frontend/docs/회원관리_회원비회원정책반영_v1.0.md`](../../frontend/docs/회원관리_회원비회원정책반영_v1.0.md)를 참고해 주시기 바랍니다.
4. M님께서는 구현된 auth 라우터 및 공통 auth/error 처리 로직을 검토해 주시기 바랍니다.

### H-3 자세히

1. 화면설계서 `docs/planning/02_screen-design.md`가 **v3.6**으로 갱신되었습니다 (2장 표, 2-6, 8-1).
2. 비회원 시작 시 사용자 흐름이 **로그인 화면(#startScreen) → STEP 1 서비스 기능 소개(#step1Screen, 기능 카드 3종·비의료 안내) → STEP 2 서비스 이용 동의(#step2Screen, 전체 동의·필수 3종 직접 체크·처리방침 링크·동의하고 시작하기)**의 2단계 독립 화면으로 분리되었습니다.
3. 백엔드 `POST /start` 사양(`agree_terms`, `age_confirmed`, 쿠키 생성, 303 리다이렉트)은 기존 그대로 유지됩니다.
4. M님 담당 문서인 `docs/01_공통규칙.md`(4.3절 및 부록 A S-00 설명/흐름도)와 `docs/02_api-spec.md`(5장 S-00 행)에 변경된 2단계 분리 온보딩 플로우 설명을 동기화해 주시기 바랍니다.

### H-2 자세히

1. 시작 화면(`frontend/features/profile/start.html`): 필수 동의 체크박스 2종(`agree_terms`, `age_confirmed`) 및 검증·모달 연동이 반영되어 있습니다.
2. 개인정보 처리방침(`frontend/features/profile/privacy.html`): ⑤ 쿠키 항목(2줄)이 반영되어 있습니다.
3. 확인 후 M님 문서의 요청함에서 **M-7 상태를 '끝남'으로 변경** 부탁드립니다.

### H-1 자세히

1. 화면설계서 **7-1, 8-3-1, 8-8-1, 9장**을 확인해 주세요. 사용자가 하단을 **화장대·통합 분석·제품 간 비교·내 정보** 4개 탭으로 지정했고, 프로필은 내 정보의 하위 메뉴로 정했습니다.
2. **문서 반영 완료(사용자 요청):** `docs/02_api-spec.md` v1.8의 5장에 `GET /analysis`(루틴 선택, `features/analysis/home.html`), `GET /me`(내 정보 메뉴, `features/profile/me.html`), 5-2 전달값·5-3 연결 현황을 기록했습니다. 내용을 확인해 주세요. `/profile`의 화면 이름은 **내 프로필**이며 최초 시작 후 프로필 입력·저장·건너뛰기 흐름은 유지합니다.
3. **문서 반영 완료(사용자 요청):** `docs/01_공통규칙.md` 4.3·부록 A의 4개 탭·프로필 하위 진입을 맞췄습니다. MVP 범위·저장소 밖 PRD에서 진입 화면 설명을 보충할 필요가 있는지도 확인해 주세요. 새 데이터 항목이나 Must/Should 기능 범위를 추가한 것은 아닙니다.
4. 이번 화면 연결 과정에서 추가한 서버 코드 `backend/features/analysis/{pages,routes,schemas,service,repository}.py`, `main.py`의 라우터 등록, `backend/features/profile/pages.py`의 `/me`를 검토해 주세요. 공통 성분 분석·비교 결과 저장/재조회·본인 기록 보호를 구현했고, 기능성 중복 계산·교체 분석·내 기록 목록·소셜 로그인은 구현하지 않았습니다.
5. 검증: 현재 전체 테스트 **113개 통과**. 브라우저에서 모바일 프로필·검색·상단 제목, PC 검색·상단 메뉴와 검색 조건 보존·드롭다운 닫기를 확인했습니다. 실제 휴대폰 키보드·전체 운영 환경 검수는 남아 있습니다. 검토를 마치면 M 작업 기록에 **H-1 처리**로 알려 주세요.

## 6. 작업 기록

> **작업 기록 작성 규칙 (ChatGPT PM & Antigravity 협업 기준)**
> 1. H 담당 브랜치(`feature/work_H`)에서 실제 수행한 작업만 기록한다.
> 2. 수정한 파일과 파일별 변경 내용을 구체적으로 작성한다.
> 3. 테스트를 실행했다면 명령과 결과를 기록한다. (테스트하지 않았다면 `미실행`으로 표시)
> 4. Git 상태는 `미커밋` / `커밋 완료` / `Push 완료` / `PR 생성` / `머지 완료`로 구분한다.
> 5. 다른 담당자 J·M에게 필요한 요청이나 공유 사항을 기록한다.
> 6. ChatGPT PM의 판단이 필요한 정책이나 기술적 쟁점은 `[PM 판단 필요]`로 별도 표시한다.
> 7. 작업을 완료할 때마다 해당 기록을 갱신한다.

| 날짜 | 작업명 | 수정 파일 | 주요 변경 내용 | 테스트 결과 | Git 상태 | 다른 담당자가 알아야 할 사항 |
|---|---|---|---|---|---|---|
| 12-20 | 모바일 하단 탭바 숨김 시 이브 플로팅 구슬 퇴장 애니메이션 고도화 및 UI 간격 규칙 보고서 작성 | `frontend/assets/css/app.css`<br>`frontend/common/components/eve_widget.html`<br>`frontend/docs/UI간격_단일고정토큰통일및디자인시스템규칙반영_v1.0.md` | • 스크롤 다운 시 하단 탭바 숨김(`.tab-bar-hidden`)과 연동하여 이브 플로팅 구슬이 화면 하단으로 완전히 부드럽게 퇴장(`translateY(calc(100% + 80px))`, `opacity: 0`, `pointer-events: none`)하도록 CSS 트랜지션 고도화.<br>• 스크롤 업 시 즉시 원위치 복귀(`opacity: 1`, `pointer-events: auto`), PC 데스크톱(`min-width: 900px`)에서는 항상 안정적으로 노출되도록 미디어 쿼리 오버라이드 보장.<br>• UI 간격 단일 고정 토큰 통일 및 디자인 시스템 규칙 산출물 보고서 작성 완료.<br>• 관련 UI/홈/탐색/챗봇 회귀 테스트 223개 100% 통과. | `pytest` 223개 통과 | 커밋 완료 | **공통**: 모바일 하단 탭바 숨김 시 이브 플로팅 구슬 겹침 방지 및 완전 퇴장 애니메이션 적용 완료 |
| 12-20 | 올리브영 스타일 1줄 sticky 필터·정렬 칩 바 구현, 화면·글씨 겹침 방지 및 회귀 테스트 통과 | `frontend/assets/css/app.css`<br>`frontend/features/products/explore.html`<br>`frontend/features/products/search.html`<br>`backend/features/products/routes.py`<br>`backend/features/products/pages.py`<br>`backend/features/products/service.py`<br>`backend/features/products/repository.py`<br>`tests/features/products/test_search_ux.py` | • 탐색 기본(`/explore`) 및 검색결과(`/search?purpose=explore`) 1줄 sticky 필터·정렬 칩 바 신설.<br>• `top: 0; z-index: 20` 100% 불투명 배경 및 1px 구분선 적용 (뒤 카드 비침 방지).<br>• 검색창 포커스/타이핑 시 칩 바 즉시 숨김 및 `.sticky-filter-bar[hidden]` 선언으로 화면 겹침 100% 방지.<br>• 정렬 바텀시트, 카테고리 칩, 기능성/알레르기 안심 칩 AND 연동 및 0건 시 빈 상태 + 필터 초기화 지원.<br>• 전체 518개 회귀 테스트 중 517개 통과 (1 skipped). | `pytest` 517개 통과 (1 skipped) | 커밋 완료 | **공통**: 올리브영 스타일 1줄 sticky 필터·정렬 칩 바 구현 및 화면 겹침 방지 적용 완료 |
| 12-20 | 분석 탭 기본 진입을 '내 루틴 점검'에서 '제품 비교'로 변경 | `frontend/features/analysis/home.html`<br>`tests/features/analysis/test_navigation.py` | • 하단 분석 탭(/analysis) 진입 시 기본 서브탭이 '제품 비교'로 즉시 열리도록 default_tab 및 버튼·패널 활성 상태 조정.<br>• panel-compare를 기본 활성화 및 DOM 상단 배치, panel-routine을 기본 hidden 처리.<br>• ?tab=routine 파라미터 전달 시 루틴 점검 탭 활성화되는 기존 동작 보존.<br>• 기본 진입 검증 테스트(test_analysis_tab_defaults_to_compare) 추가 및 전체 테스트 통과. | `pytest` 101개 통과 | 커밋 완료 | 없음 |
| 12-20 | KCA 성분 시드(ingredients.csv) 갱신 및 챗봇 별칭 설정(alias_groups_config.json) 반영, 시드·챗봇 전수 테스트 통과 | `data/seed/ingredients.csv`<br>`backend/features/chatbot/alias_groups_config.json` | • 다운로드 폴더의 `ingredients_kca_merged.csv`를 `data/seed/ingredients.csv`로 덮어쓰기 완료 (대한화장품협회 KCA 별칭 719건 보강).<br>• `alias_groups_config.json`을 `backend/features/chatbot/`으로 복사하여 챗봇 성분 그룹핑 설정 반영.<br>• `check_seed.py`(13개 파일 79,360줄 정상), `test_check_seed.py`(22개 통과), `test_postgres_seed.py`(6개 통과), 챗봇 전체 테스트(167개) 100% 통과. | `pytest` 시드(28개) 및 챗봇 전체(167개) 100% 통과 | PR 생성 (#129) | **J**: KCA 성분 별칭 시드(ingredients.csv) 반영 완료 공유 (필요 시 build_db 실행)<br>**M**: 챗봇 별칭 설정(alias_groups_config.json) 및 시드 갱신 반영, 전수 테스트 통과 확인 및 PR 머지 부탁 |
| 12-20 | 이브 성분 라우팅 회귀 테스트 DB 픽스처 신설 및 살리실산 별칭 seed 추가 | `data/seed/ingredients.csv`<br>`tests/features/chatbot/test_review_fixes.py` | • 실제 schema.sql 및 ingredients.csv를 적재하는 `ingredient_session` 픽스처 구성하여 CI 환경에서도 실제 SQL 조회 기반 테스트가 구동되도록 개선.<br>• 87번 살리실릭애씨드에 '살리실산' 별칭 추가 및 '살리실산이 뭐야/무슨 역할이야' 라우팅 검증 추가.<br>• PostgreSQL/SQLite 스키마 및 쿼리 컬럼명 100% 일치 확인 및 챗봇 143개 테스트 통과. | `pytest` 챗봇 143개 및 seed/PostgreSQL 검증 100% 통과 | Push 완료 | **M**: CI 회귀 테스트 DB 픽스처 적용 및 ingredients.csv 살리실산 별칭 추가 확인 부탁 |
| 12-20 | 이브(EVE) 챗봇 3대 상호작용 개선: 도움말/자기소개 라우팅, 성분 정의 분기 처리, 구매 추천 가드레일(방안 A) 적용 | `backend/features/chatbot/service.py`<br>`backend/features/chatbot/tools/search_my_vanity.py`<br>`backend/features/chatbot/prompts/eve_tool_router.md`<br>`tests/features/chatbot/test_review_fixes.py` | • **1. 도움말/자기소개 의도 (`help`/`capabilities`)**: "너 할 줄 아는 게 뭐야" 등 감지 시 이브 3대 핵심 기능(내 화장대 성분 찾기, 제품 성분·안전성 확인, 제품 비교) 안내 및 추천 질문 칩(`pick_product`) 3종 반환 (구매 추천/금지어 원칙 엄수).<br>• **2. 성분 정의 질문 분기**: "살리실릭애씨드가 뭐야" 등 질문 시 제품 검색 오작동 방지 및 DB 내 배합 목적 미등록 상태 정직 안내 + 성분 사전 링크 액션 반환 (`search_my_vanity.py` 조사 결합 정규식 보완).<br>• **3. 구매 추천 가드레일 (방안 A)**: "살리실산 들어간 클렌징폼 추천해줘" 등 구매 추천 유도 시 "특정 제품 구매 추천은 어렵지만 검색 화면에서 성분 조건으로 찾아보실 수 있어요." 안내 + 검색 화면 이동 버튼(`navigate_to("search")`) 반환.<br>• 골든셋 40문항 및 챗봇 테스트 159개 100% 통과. | `pytest` 챗봇 관련 159개 및 전체 회귀 테스트 통과 | 작업 완료 | **M**: 이브 챗봇 3대 상호작용 라우팅 및 도구 보완 완료 확인 및 PR 검토 부탁 |
| 12-20 | 이브(EVE) 채팅창 상·하단 반투명 블러 페이드 오버레이 교체 및 배경 토큰 통일, 컨텍스트 칩 중복 방지 | `frontend/common/components/eve_widget.html` | • 상·하단 독립 오버레이 레이어(`.eve-top-fade`, `.eve-bottom-fade`) 신설 및 z-index: 10 배치, `backdrop-filter: blur(14px)` 및 `mask-image: linear-gradient` 부드러운 페이드아웃 적용.<br>• header 및 `.eve-footer` 배경 `transparent` 및 z-index: 20으로 상단 배치하여 글자·버튼 선명도 유지.<br>• 배경 토큰 `--eve-bg: #F8F6F9` 단일 변수 통일로 상·하단 미세 단차 및 경계선 0% 제거.<br>• 제품 상세 화면 진입 시 컨텍스트 칩 문구 중복("제품 상세 · 제품 상세" 등) 방지 처리.<br>• 전체 459개 테스트 100% 통과 (458 passed, 1 skipped). | `pytest` 459개 통과 (458 passed, 1 skipped) | PR 생성 | **공통**: 이브 챗봇 상·하단 블러 페이드 오버레이 적용 및 배경 단차 정리 완료 |
| 12-19 | 이브(EVE) 채팅창 UI/UX 최종 통합 고도화: 타임스탬프 정렬, textarea 자동 높이, 하단 오버레이·불투명화 및 상·하단/Q1~Q3 양끝 마스크 페이드 적용 | `frontend/common/components/eve_widget.html` | • 타임스탬프 absolute 배치 및 '읽음' 표시 독립 정렬로 사용자 말풍선 우측 밀림 현상 완전 해소.<br>• 입력창 textarea 자동 높이 조절(1~4줄, max 108px) 및 Enter 전송 / Shift+Enter 줄바꿈 단축키 지원.<br>• 하단 구분선 제거 및 하단 푸터(#eveBottom) 오버레이 배치, ResizeObserver 기반 메시지 패딩 자동 동적 계산.<br>• 메시지 영역 상·하단 대칭 mask-image 세로 페이드아웃 적용.<br>• 하단 푸터 100% 솔리드 불투명 배경(#F8F6F9) 및 상단 44px 세로 페이드 커튼(::before) 적용 (글자 비침 0% 차단).<br>• 추천 질문 Q1~Q3 1줄 가로 스크롤 레이아웃 및 좌우 여백(14px) 일치화, 수평 mask-image 양끝 페이드 적용.<br>• 캡슐 입력바(.composer, --composer-bg) 및 버튼 100% 솔리드 화이트 불투명화 처리. | `pytest` 116개 통과 | 머지 완료 (#120) | **모두**: 이브 챗봇 UI/UX 최종 통합 고도화 반영 완료 |
| 12-19 | M-29 처리: 이브 되묻기 제품 선택 버튼(pick_product, pick_compare) 클릭 시 원질문 및 선택 제품 ID 동시 전달 보완 | `frontend/common/components/eve_widget.html` | • 되묻기 버튼 클릭 시 사용자 말풍선에는 선택한 제품명을 표시하고, 백엔드 API에는 원래 질문(`lastQ`)과 선택 제품 번호(`target_product_id` 또는 `compare_product_id`)를 함께 전송하도록 `ask(lastQ, null, extra, label)` 수정.<br>• `pick_product`와 `pick_compare` 흐름 모두 원질문 맥락 보존 및 챗봇 테스트 116개 통과. | `pytest` 116개 통과 | PR 생성 | **M**: M-29 원질문 전달 수정 확인 부탁 |
| 12-19 | 이브(EVE) 하단 Q1 칩 상단 구분감 및 메시지 잘림 버그 수정 | `frontend/common/components/eve_widget.html` | • **하단 배경 단일 톤 통일**: 하단 칩/입력창 컨테이너(`.chat__bottom`)에 적용되어 있던 투명 그라데이션 배경을 단일 `#F8F6F9`로 수정하여 Q1 칩 상단에 생기던 반투명한 단차/구분 경계선을 완전 제거.<br>• **메시지 스크롤 하단 여백 확보**: `.chat__messages`의 하단 패딩을 `10px`에서 `20px`로 확장하여 마지막 말풍선이 Q1 칩 바로 위에서 답답하게 잘려 보이지 않고 깔끔하게 보이도록 개선.<br>• 챗봇 테스트 116개 및 전체 회귀 테스트 통과. | `pytest` 116개 통과 | 작업 완료 | **공통**: 이브 챗봇 하단 Q1 상단 내용 잘림 및 배경 단차 수정 완료 |
| 12-19 | 이브(EVE) 말풍선 타임스탬프 PC hover 연동 및 모바일 탭 토글/3초 자동 소멸 개선 | `frontend/common/components/eve_widget.html` | • **말풍선 옆 배치 레이아웃**: 말풍선 컨테이너(`.msg`)를 가로 flex(`row`/`row-reverse`)로 재구성하여 이브 메시지는 말풍선 우측 하단 옆, 사용자 메시지는 말풍선 좌측 하단 옆에 타임스탬프(`10px #97928D`)가 위치하도록 정돈.<br>• **PC Hover 시 표시 및 사라짐**: 마우스 오버 시 `opacity: 1`로 부드럽게 노출되고 마우스가 벗어나면 즉시 사라지도록 CSS `:hover` 기반으로 동작 정리.<br>• **PC 클릭 시 고정 방지**: PC 마우스 클릭 시 `.is-time-open` 클래스가 토글되어 고정되던 문제를 방지하고, 모바일 터치 환경에서만 탭 시 표시 후 3초 뒤 자동 페이드아웃되도록 개선.<br>• 전체 441개 회귀 테스트 통과 (440 passed, 1 skipped). | `pytest` 441개 통과 (440 passed, 1 skipped) | 작업 완료 | 없음 |
| 12-19 | 이브(EVE) 선제 말걸기 툴팁 말풍선 및 2단계 Mute(당일 안보기 + 대화창 영구 토글) 기능 구현 | `frontend/common/components/eve_widget.html` | • **선제 말풍선 툴팁(#eveTooltip)**: 페이지 진입 1.8초 후 화면 컨텍스트별 맞춤 팁(제품상세 성분겹침, 화장대 기능성 분석, 루틴 주의성분 등) 3.8초간 자동 노출 및 터치 시 해당 질문을 품고 대화창 즉시 실행.<br>• **1단계 당일 Mute ([X] 닫기)**: 말풍선 우측 [X] 클릭 시 당일 자정까지(`eve_proactive_mute_until`) 선제 말풍선 침묵 처리.<br>• **2단계 영구 Mute (대화창 헤더 토글)**: 이브 대화창 헤더 상단에 말걸기 팁 끄기/켜기 아이콘 버튼(#eveBtnTipMute) 연동 및 영구 상태(`eve_proactive_disabled`) 토글 지원.<br>• **스팸 방지 & 인터랙션 연동**: 세션당 최대 2회 노출 제한, 스크롤 다운 숨김 및 챗봇 창 열림 시 자동 은닉 처리.<br>• 전체 340개 테스트 100% 통과 (339 passed, 1 skipped). | `pytest` 340개 통과 | 작업 완료 | **공통**: 이브 플로팅 챗봇 선제 말풍선 툴팁 및 2단계 침묵/Mute 제어 기능 구현 완료 |
| 12-19 | 분석 결과 화면 UX 개선 및 정보 전달력 강화 (TASK 06) | `frontend/features/analysis/result.html`<br>`frontend/features/analysis/compare.html` | • 루틴 분석 및 교체 분석 상단 요약 카드에 공통규칙 §4.2.3 표준 판정 배지(`ui.verdict_badge`) 복원.<br>• 루틴 분석 결과 상단에 3줄 핵심 요약(`result.summary`) 및 데이터 한계·제외 사유(`report.missing`) 안내 박스 노출.<br>• 루틴 교체 분석 상단에 교체 요약(추가/제외/중복 변화) 및 검수 안내 노출.<br>• 공통 성분 탭 칩에 수량 표기(`공통 성분 (N)`) 및 표준 성분 사전(`/ingredients/{id}`) 직접 링크 연동.<br>• 제품 비교 화면 상단에 비교 핵심 요약 카드(`result.summary.same`, `different`, `unverified`) 연동.<br>• 전체 340개 회귀 테스트 100% 통과 (339 passed, 1 skipped). | `pytest` 340개 통과 | 커밋 완료 | **공통**: 백엔드 계산식 및 스키마 변경 없이 프론트엔드 템플릿 전달력 및 데이터 한계 투명성 강화 완료 |
| 12-19 | 첫 제품 비교 진입 경로 및 홈 연동 개선 (TASK 04) | `frontend/features/home/home.html`<br>`tests/features/products/test_compare_entry.py` | • 홈 화면 [제품 비교하기] 버튼의 진입 경로를 기존 분석 홈 앵커(`/analysis#compare`)에서 비교 검색 화면(`/search?purpose=compare`)으로 직접 연결.<br>• 제품 상세를 거치지 않고도 탐색 및 홈에서 즉시 비교 검색을 시작할 수 있도록 사용자 흐름 개선.<br>• 비교 진입 흐름 및 파라미터 검증 단위 테스트(`test_compare_entry.py`) 추가.<br>• 전체 340개 회귀 테스트 100% 통과. | `pytest` 340개 통과 | 커밋 완료 | 없음 |
| 12-19 | 이브(EVE) 플로팅 UI/UX 고도화: 56px 축소, 고가독성 배지, Top버튼 좌측 분리 및 스크롤 반응형 수직 토글 구현 | `frontend/common/components/eve_widget.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/base.html` | • 이브 플로팅 구슬 크기 모바일 표준(56px) 및 바운스 높이 축소<br>• 이브 알약 배지 고가독성 스타일(ExtraBold 800, 딥 블랙 #111213, 음수 자간, 1px 테두리) 및 상하좌우 정중앙 정렬<br>• 오터치 방지를 위해 최상단 이동(Top) 버튼을 좌측 하단(left: 16px)으로 분리 배치<br>• 아래로 스크롤 시 제자리 수직 슬라이드 다운(translateY 42px, 0.48s) 숨김 및 위로 스크롤 시 재등장하는 스크롤 반응형 스마트 토글 구현 | 뷰포트 및 스크롤 인터랙션 검증 완료 | 커밋 완료 | 공통: 이브 플로팅 챗봇 위젯 및 Top 버튼 반응형 UI/UX 고도화 완료 |
| 12-19 | 제품 카드 액션 버튼 구조 개편 및 소프트 파스텔 틴트 스타일링 적용 | `frontend/features/products/search.html`<br>`frontend/assets/css/app.css` | • 카드 하단에 화장대 추가와 비교 담기 버튼이 중복 적층되어 시각적 피로도를 주던 구조를 유입 목적(purpose) 기반 단일 주 액션으로 개편.<br>• 일반 탐색(`purpose=explore`) 시 이미지 우측 상단 플로팅 반투명 [⚖️ 비교 담기] 오버레이 버튼 배치, 카드 하단은 [+ 화장대에 추가] 단일 주 버튼 유지.<br>• 올리브영/화해 레퍼런스 기반 회색 박스 대신 부드러운 소프트 블루 파스텔 틴트(배경 `#EFF6FF`, 텍스트 `#2563EB`, 테두리 `#DBEAFE`) 액션 버튼 및 모던 슬레이트 톤(`.pill-in-vanity`) 상태 배지 적용.<br>• 전체 340개 테스트 통과 (339 passed, 1 skipped). | `pytest` 340개 통과 | 커밋 완료 | **공통**: 제품 카드 액션 버튼 시각적 피로도 해소 및 소프트 파스텔 틴트 스타일링 적용 완료 |
| 12-19 | 제품 검색 고도화: 자동완성 정제, 1순위 정확 매칭, 검색 일치 배지, 가격 색상 정돈 및 무한 스크롤 구현 | `backend/features/products/repository.py`<br>`frontend/features/products/search.html`<br>`frontend/assets/css/app.css` | • 자동완성 [브랜드명] [제품명] 중복 제거 및 최대 8건 고유 추천 정돈<br>• 자동완성 폰트 크기(13.5px) 검색창 일치화, 좌측 돋보기 아이콘 추가 및 볼드체 해제<br>• 자동완성 선택 시 상세 직행 대신 검색 결과 리스트로 이동하되 선택/정확 일치 제품이 최상단 1순위 랭킹되도록 검색 로직 고도화<br>• 1순위 정확 일치 제품 카드에 '검색 일치' 배지를 브랜드명 우측 끝 한 줄 배치로 적용하여 그리드 줄높이 균일화<br>• 최근 검색어 칩 X 삭제 버튼 주변 사각형 잔상 제거<br>• 제품 카드 및 루틴 내 제품 금액 색상을 파란색에서 다크 차콜 볼드(`var(--color-text, #1E293B)`)로 통일하여 가독성 및 시각적 정돈감 개선<br>• 제품 검색 결과 하단에 `IntersectionObserver` 기반 자동 무한 스크롤(스크롤 바닥 도달 전 다음 페이지 20개 비동기 추가 로딩) 구현 및 로딩 스피너/완료 안내 추가 | `pytest` 340개 통과 (339 passed, 1 skipped) | 커밋 완료 | **공통**: 제품 검색 UI/UX 고도화 및 무한 스크롤 구현 완료 |
| 12-19 | 상품명(clean_name/product_name) 노출 정책 화면설계서 v5.5 반영 및 H-10 요청 완료 정리 (M-24 처리) | `docs/planning/02_screen-design.md`<br>`docs/team/H_프론트엔드.md` | • 제품 검색 결과 그리드 및 제품 카드는 기획/프로모션 수식어가 포함된 원본 상품명(`product_name`) 온전 노출 유지 명시<br>• 실시간 자동완성 패널·비교 바구니·루틴 분석/비교 요약 표 등 좁은 영역은 순수 상품명(`clean_name`, 없을 시 `product_name`) 우선 노출 규칙 동기화<br>• 화면설계서 v5.5 갱신 및 H-10 요청함 상태 '끝남' 정리 완료 | 문서 검증 완료 | 미커밋 | **M**: M-24 처리 완료 (화면설계서 v5.5 동기화 및 H-10 요청함 상태 '끝남' 정리 완료) |
| 12-19 | 마이아카이브 레이아웃 재구성·중복 메뉴 제거 및 전역 상단 헤더 구분선 제거 | `frontend/features/profile/me.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css` | • 프로필 카드 최상단 배치 및 화장대/분석 바로가기 위젯 2열 균등 배치<br>• 중복 노출되던 '내 활동 관리' 리스트 메뉴 완전 제거<br>• 전 화면 상단 헤더(brand-strip, page-header) 하단 구분선 및 그림자 제거 (테두리 0px, box-shadow none)<br>• 탭 바 활성 탭 및 탐색 서브화면 복귀 흐름 정돈 | 단위 테스트 및 360/375/390px 뷰포트 검증 완료 | PR 생성 | 없음 |
| 12-19 | 홈 화면 미구현 다이어리 제거 및 성분 겹침·알레르기 고시 성분 표기 정확도 개선 (TASK 01 / TASK 01.1) | `frontend/features/home/home.html`<br>`backend/features/products/pages.py`<br>`tests/features/home/test_home_header.py`<br>`tests/features/products/test_products.py` | • 홈 화면 미구현 다이어리/캘린더 섹션 제거<br>• 성분 겹침 위험 오인 카피('유의', '양호', '25종 주의') 제거 및 중립적 팩트 카피 적용<br>• 알레르기 고시 성분 안내를 라벨 표기 기반('표기된 고시 성분 없음', 'N개 제품 표기')으로 전환<br>• 루틴 내 전성분 미제공 제품 감지 및 결측 상태 안내('전성분 정보 없음', '전성분 미제공 제품 포함') 구현 | `pytest` 324개 통과 | 커밋 완료 | 없음 |
| 12-19 | 로그인 화면 뒤로가기 버튼 회색 배경 제거 및 아이콘 UI 깔끔화 | `frontend/features/profile/start.html` | • `.btn-back-icon` 회색 둥근 사각형 배경(`background: none; background-color: transparent; border: none; box-shadow: none;`) 제거<br>• 뒤로가기 화살표 SVG 아이콘(`22×22px`) 크기/색상 및 좌측 상단 위치 유지<br>• 모바일 접근성 표준 48×48px 터치 영역 및 기존 뒤로가기(`closeStartScreenToWelcome()`) 기능 온전히 유지 | 단위 테스트 48개 통과 | PR 생성 | 없음 |
| 12-18 | 12/22 발표 최종 스프린트 계획 수립 및 웹 대시보드 제작 | `docs/planning/09_final-sprint-and-presentation-plan.md`<br>`frontend/sprint-dashboard.html`<br>`docs/README.md`<br>`docs/00_팀작업방식.md` | • 12/22 발표 대비 9대 과제 우선순위, 기준선(Stop Line), 인원별 통합 마스터 타임테이블 수립<br>• 챗봇 MVP 스코프(3대 추천 질문 칩) 및 판정 기준, 강사 피드백(DB 외 제품) 2단계 방어 논리 및 실전 Q&A 대본 작성<br>• 브라우저에서 인터랙티브하게 확인 가능한 발표 스프린트 웹 대시보드(`frontend/sprint-dashboard.html`) 제작 | 미실행 | 커밋 완료 | **모두**: 12/22 발표 최종 스프린트 계획 및 대시보드 확인 부탁 |
| 12-18 | 배포 환경 문서 최신화 (GCP → Vercel + Supabase PostgreSQL) | `docs/01_공통규칙.md`<br>`README.md`<br>`docs/planning/01_mvp-scope.md`<br>`docs/04_vercel-supabase-guide.md`<br>`docs/05_ga4-gtm-beginner-guide.md` | • 공통규칙 0장 기술 스택 및 7장 미결 항목에서 GCP(Cloud Run·Cloud SQL)를 Vercel + Supabase(PostgreSQL) 배포 완료로 최신화<br>• README.md, MVP 범위(01_mvp-scope.md S5), 배포/GA4 가이드 문서 내 배포 스택 표기 동기화 | 단위 테스트 315개 통과 (로컬 psycopg 미설치 제외) | Push 완료 | **모두**: 배포 스택 문서 동기화 완료 |
| 12-18 | 발표자료 아키텍처 다이어그램·모션 그래픽 뷰어 제작 및 시작 화면 동의 바텀시트 연동 정리 | `frontend/architecture-graphic/*`<br>`frontend/motion-graphic/*`<br>`frontend/features/profile/start.html` | • 발표자료 7페이지용 16:9 반응형 및 정적 캡처 모드 지원 기술 아키텍처 다이어그램(`index.html`, `style.css`, `script.js`) 제작<br>• 발표자료 모션 그래픽 및 슬라이드 뷰어(`slide_view.html`) 제작<br>• 시작 화면(`start.html`) SNS 간편 로그인 클릭 시 약관 동의 바텀시트 바로 노출 연동 및 버튼 인터랙션 정돈 | `.\.venv\Scripts\pytest.exe` (268 통과) | PR 생성 | 없음 |
| 12-18 | 시작 화면 약관 동의 바텀시트 디자인 적용 및 '동의하고 시작하기' 버튼 연동 | `frontend/features/profile/start.html` | • 서비스 이용 동의 바텀시트(#step2Screen) 디자인 고도화: 상단 중앙 핸들 바, 타이틀('시작하기 전에 확인해 주세요') 및 서브설명 적용.<br>• 전체 동의 직하단 1px 연회색 구분선(`border-bottom: 1px solid #EDEDED`) 배치.<br>• 모든 개별 체크박스 항목(라벨 및 '자세히' 버튼) 모바일 전 뷰포트에서 엄격한 1줄(`white-space: nowrap`) 유지.<br>• 파란색 체크박스(#2563EB), [필수] 블루 뱃지, 밑줄 처리된 '자세히' 및 '개인정보 처리방침' 링크 적용.<br>• 바텀시트 하단 제출 버튼 문구를 '동의하고 시작하기'로 단일 풀 너비 프라이머리 버튼(높이 52px, border-radius 14px) 적용 및 SNS 로그인 클릭 시 팝업 없이 바텀시트 즉시 노출 연동. | `.\.venv\Scripts\pytest.exe` (35 통과) | PR 생성 (#103) | 없음 |
| 12-16 | 서비스 이용 동의 바텀시트 항목 순서 재배치 및 '자세히' 버튼·360px 모바일 1줄 반응형 레이아웃 개선 | `frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md` | • 동의 항목 순서 변경: 1순위 정보 수집·이용 동의 → 2순위 비의료 정보 확인 → 3순위 만 14세 이상<br>• 버튼 문구 '자세히 보기' → '자세히' 간소화<br>• 360px/390px 뷰포트에서 라벨 1줄 유지 및 텍스트 클리핑 방지 CSS 미세 조정<br>• 화면설계서(02_screen-design.md) STEP 2 사양 동기화 및 268개 전체 테스트 통과 | `.\.venv\Scripts\pytest.exe` (268 통과) | Push 완료 | **M**: 동의 바텀시트 항목 순서 변경 및 화면설계서 동기화 완료 |
| 12-16 | 신규 웰컴 화면 구현 및 화장대 컬렉션·독립 플로팅 카드 레이아웃 적용 | `frontend/features/profile/start.html`<br>`frontend/assets/img/welcome/*` | • 신규 웰컴 화면(#welcomeScreen) 구현: 상단 브랜드 로고(B 핑크/A 블루), 헤드카피, 폰 화장대 프레임, 플로팅 카드 3종(루틴·성분분석·제품비교), 하단 CTA 버튼<br>• 플로팅 카드 3종 간 겹침 방지(0.0px² 격리 배치) 및 화장대 선반 하단 확장(142px)/화장품 이미지 크기 확대(세럼 100px, 크림 68px, 튜브 102px)<br>• 화장대 주변 은은한 파스텔 블루/핑크 앰비언트 글로우 및 프레임 섀도우 적용으로 중앙 공간 시각적 밀도 완성<br>• 기존 로그인(#startScreen)·비회원 약관 동의(#step2Screen) 화면 전환 및 SNS 로그인·세션 생성 로직 100% 보존 | `.\.venv\Scripts\pytest.exe` (232 통과) | PR 생성 (#75) | **M**: 신규 웰컴 화면 전환 및 기존 로그인/약관동의/비회원 세션 연동 검증 완료 |
| 12-15 | 로그인 화면 소셜 로그인 버튼 가로 바 형태로 변경 (비회원 버튼과 규격 일치화) | `frontend/features/profile/start.html` | • 기존 원형 아이콘(48×48px)에서 가로 바(Full-width Bar) 형태로 개편<br>• 카카오·구글·네이버 버튼 크기(`height: 52px`), 모서리 둥글기(`border-radius: 14px`), 폰트(`15px, 600`)를 '비회원으로 간편 시작' 버튼과 일치화<br>• 좌측 로고 아이콘 + 중앙 텍스트 배치('카카오로 계속하기', 'Google로 계속하기', '네이버로 계속하기') 적용 | `.\.venv\Scripts\pytest.exe` (232 통과) | PR 생성 (#74) | 없음 |
| 12-15 | 스플래시·로그인 화면 브랜드 로고 및 슬로건 크기 조정 | `frontend/common/components/splash.html`, `frontend/features/profile/start.html`, `docs/planning/02_screen-design.md` | • 심볼 개별 원 크기 확대(43px → 48px) 및 전체 심볼 영역(65px → 72px) 확대 (황금비율 1:1:1 겹침 및 ±12px 전개 좌표 유지)<br>• 브랜드 워드마크 폰트 크기 28px 통일 및 슬로건 크기(13.5px → 14px), 행간(1.5), 간격(10px) 최적화<br>• 화면설계서 7-7 스펙 동기화 | `.\.venv\Scripts\pytest.exe` (232 통과) | PR 생성 (#74) | 없음 |
| 12-15 | 로그인 및 서비스 소개 화면 슬로건 문구 변경 (나의 화장품을 기록하고 분석하는 개인 맞춤형 뷰티 아카이브) | `frontend/features/profile/start.html` | • 메인 로그인 화면(#startScreen) 및 온보딩 서비스 기능 소개 화면(#step1Screen) 슬로건 문구를 '나의 화장품을 기록하고 분석하는<br>개인 맞춤형 뷰티 아카이브'로 변경<br>• 두 줄 배치에 맞춰 .brand-slogan line-height: 1.45 적용 | `.\.venv\Scripts\pytest.exe` (232 통과) | PR 생성 (#74) | 없음 |
| 12-15 | 뷰티 아카이브 서비스 라이팅 스타일 정책 v1.0 전사 적용 (공통규칙·화면설계서·CLAUDE.md·템플릿 해요체 표준화) | `docs/01_공통규칙.md`<br>`docs/planning/02_screen-design.md`<br>`CLAUDE.md`<br>`backend/common/errors.py`<br>`frontend/features/**/*.html`<br>`tests/**` | • PM 승인 서비스 라이팅 스타일 정책 v1.0 전사 반영: 기본 어체 해요체(~요), 버튼 명사/행동형 라벨, 오류 시 해결책 안내, 객관적·중립적 표현 확립.<br>• 공통규칙 1.8, 화면설계서 7-8 가이드라인 수록 및 CLAUDE.md AI 규칙 반영.<br>• 홈·성분·제품상세·루틴분석·비교·온보딩 전 템플릿 안내 문구 해요체 통일 및 에러 안내 수정.<br>• 회귀 테스트 232개 100% 통과 검증 완료. | `.\.venv\Scripts\pytest.exe` (232 통과) | Push 완료 | **모두**: 서비스 라이팅 스타일 정책 v1.0 전사 적용 완료 |
| 12-15 | 시작 화면(start.html) SNS 계정 간편 시작 구분선 위치를 비회원 시작 버튼 바로 위로 변경 | `frontend/features/profile/start.html` | • 시작/로그인 화면(#startScreen) 하단 액션 영역에서 소셜 아이콘 3종 아래에 구분선 및 'SNS 계정으로 간편 시작' 텍스트를 배치하여 '비회원으로 간편 시작' 버튼 바로 위로 위치 조정 | `pytest tests/features/profile/test_start.py` (7 통과) | 커밋 완료 | 없음 |
| 12-15 | 검색창 UI 개선 및 seed 검사 단위 테스트 규격(clean_name, price) 보완 | `frontend/assets/css/app.css`<br>`frontend/base.html`<br>`frontend/features/home/home.html`<br>`frontend/features/ingredients/search.html`<br>`frontend/features/products/search.html`<br>`tests/features/home/test_home_header.py`<br>`tests/features/products/test_search_ux.py`<br>`tests/test_build_db.py`<br>`tests/test_check_seed.py` | • 홈 및 제품 검색 화면 검색창 UI/UX 통일 (돋보기/지우기 버튼, 워딩 간소화, 카테고리 칩 바 정리)<br>• products.csv 변경(clean_name, price 열 추가)에 맞춰 test_build_db 및 test_check_seed mock 데이터 헤더/함수 규격 동기화 | `pytest tests/` (229 통과) | 커밋 완료 | 없음 |
| 12-15 | 원본 엑셀 금액과 제품 DB·프론트 카드 연결 (이번 작업 임시 담당 H) | `data/seed/products.csv`<br>`backend/common/schema.sql`<br>`data/scripts/check_seed.py`<br>`backend/features/products/repository.py`<br>`backend/features/products/schemas.py`<br>`backend/features/products/service.py`<br>`frontend/features/products/search.html`<br>`frontend/common/_macros.html`<br>`frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`docs/02_api-spec.md`<br>`docs/03_data-contract.md` | • 원본 마스터 엑셀(V8)의 `확정` 시트 `price` 열을 `product_id` 기준으로 `products.csv`에 1,600개 전부 연결<br>• DB `product.price` 컬럼 추가 및 개발 DB 재빌드, 검색/API의 `ProductSummary.price` 응답 연동<br>• 홈 둘러보기와 검색 결과 카드에 제품 금액 표시 연동 및 카드 레이아웃 정리<br>• 별도 새 데이터 수집이 아니라 기존 엑셀 가격 시트를 seed·DB로 연결한 작업 | DB 검증: 전체 1,600개 제품의 `price` 채움 확인(최소 1,290원·최대 216,750원), seed 검증·재빌드 통과<br>`pytest tests/features/home/test_home_header.py tests/features/products/test_products.py -q` (42 통과) | PR 생성 (#72) | **모두**: `beauty_archive.db`를 제품 금액이 포함된 상태로 다시 만든 뒤 최신본 받기 전 재빌드 필요 |
| 12-15 | 화장대 탭 하단 제품 추가 버튼 플로팅 고정 해제 및 구분선 제거 | `frontend/features/vanity/vanity.html`<br>`frontend/assets/css/app.css` | • 화장대 탭 하단 고정 바(`.bottom-action-bar.with-tab`)를 일반 인라인 버튼(`.vanity-add-action-wrap`)으로 전환하여 스크롤 시 화면을 가리지 않고 본문 흐름에 맞게 노출<br>• 버튼 주변 불필요한 상단 구분선(`border-top`) 제거 | `pytest tests/features/vanity/` (16 통과) | 미커밋 | 없음 |
| 12-15 | 통합 분석 내 제품 간 비교 상단 여백 정돈 및 이전 분석·비교 기록 직접 노출 적용 | `frontend/features/analysis/home.html`<br>`frontend/assets/css/app.css` | • 제품 간 비교하기 카드 상단 제목 여백(`margin-top: 0`) 제거 및 서브탭 상단 정돈<br>• 이전 분석·비교 기록 안내 카드를 제거하고 최근 기록 목록을 카드 형태로 직접 렌더링 | `pytest tests/features/analysis/` (29 통과) | 미커밋 | 없음 |
| 12-15 | 제품 카드명과 용량·가격 사이 여백 제거 | `frontend/assets/css/app.css` | • 제품 카드명(`.grid-card-name`)의 고정 높이(`min-height: 2.7em`) 제거<br>• 용량·가격 영역(`.grid-card-meta`)의 `margin-top: auto`를 `margin-top: 2px`로 조정하여 제품명 바로 아래로 밀착 | `pytest` (테스트 6건 통과) | 미커밋 | 없음 |
| 12-15 | 검색 및 전체 탭 스크롤 시 하단 탭 정상 노출 처리 (search.html show_bottom_tab 활성화) | `frontend/features/products/search.html` | • 제품 탐색 및 검색 결과 화면(`purpose=explore`)에서 하단 탭이 비활성화(`desktop-only-nav`)되어 스크롤 시 하단 탭이 나오지 않던 문제를 `show_bottom_tab = true`로 변경하여 해결.<br>• 홈, 화장대, 통합분석, 성분 아카이브, 마이아카이브 등 전체 탭에서 스크롤 다운 시 숨김/스크롤 업 시 재노출 인터랙션 일관성 점검 완료.<br>• 전체 회귀 테스트 100% 통과. | `.\.venv\Scripts\python -m pytest` (228 통과) | 작업 완료 | 없음 |
| 12-15 | 검색 결과 화면 검색창 돋보기 숨김·X 우측 배치 및 '총 N개' 스타일(색상 강조 제거·regular) 적용 | `frontend/features/products/search.html`<br>`frontend/assets/css/app.css`<br>`tests/features/products/test_search_ux.py` | • 검색 완료(결과 표출) 상태에서 불필요한 검색(돋보기) 아이콘을 숨기고 X(지우기) 버튼만 우측 끝에 배치되도록 조정.<br>• 검색 결과 건수 표기('총 N개')에서 숫자 파란색 강조 컬러를 제거하고 기본 regular 두께(font-weight: 400, #4B5563)로 통일.<br>• UX 테스트 코드(`test_search_ux.py`)에 해당 상태 검증 반영 및 통과. | `.\.venv\Scripts\python -m pytest` (228 통과) | 미커밋 | 없음 |
| 12-15 | 제품 탐색 검색 결과 화면 상단 헤더 타이틀 '검색 결과' 및 건수 표기 '총 N개'로 변경 | `frontend/features/products/search.html`<br>`tests/features/products/test_search_ux.py` | • 제품 탐색(`purpose=explore`) 시 검색어(`q`) 또는 카테고리(`category`)가 입력된 결과 상태에서는 상단 헤더 및 페이지 타이틀을 '제품 탐색' 대신 '검색 결과'로 동적 변경.<br>• 검색 결과 건수 표시 영역 문구를 '검색 결과 N개'에서 '총 N개'로 통일.<br>• 초기 진입 상태에서는 기존 '제품 탐색' 타이틀 유지.<br>• 전체 회귀 테스트 100% 통과. | `.\.venv\Scripts\python -m pytest` (228 통과) | 작업 완료 | 없음 |
| 12-15 | 제품 탐색(S-01-1) 성분 동의어 검색 및 접기/펼치기 UI 구현 | `backend/features/ingredients/service.py`<br>`backend/features/products/pages.py`<br>`backend/features/products/repository.py`<br>`backend/features/products/service.py`<br>`frontend/features/products/search.html`<br>`tests/features/products/test_search_ux.py` | • 제품 탐색 화면 기존 2열 그리드/카테고리 칩/버튼 보존.<br>• 성분 검색 결과 접기/펼치기 컨트롤(기본 2개 노출, 더보기/접기 토글) 구현.<br>• 나이아신/나이아신아마이드 엄격 분리 및 영문·INCI·검증된 이명(common_names.csv) 동의어 칩 노출·필터링 지원.<br>• 전체 226개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (226 통과) | 작업 완료 | **공통**: 제품 검색 성분 동의어 및 접기/펼치기 반영 완료 |
| 12-15 | GitHub Actions CI 테스트 오류 수정 (test_search_ux.py 격리 DB 빌드 적용) | `tests/features/products/test_search_ux.py`<br>`docs/team/H_프론트엔드.md` | • `test_all_10_popular_ingredients_match_registered_products`가 `SessionLocal()` 대신 `tmp_path` 기반 격리 DB를 빌드하여 테스트하도록 수정<br>• CI 환경 `no such table: ingredient` 오류 해결 및 전체 228개 테스트 100% 통과 | `.\.venv\Scripts\python -m pytest` (228 통과) | PR 생성 | 없음 |
| 12-15 | 제품 검색 전용 화면/최근 검색어·인기 브랜드/실시간 자동완성 개편 및 순수 상품명(clean_name) 컬럼 추가 요청(H-10) 등록 | `frontend/features/products/search.html`<br>`frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`docs/team/H_프론트엔드.md` | • **제품 검색 전용 화면 및 UX 개편**: 초기 진입 시 최근 검색어(개별 삭제/전체 삭제/localStorage 연동), 지금 많이 찾는 브랜드 TOP 10 2열 랭킹, 추천 키워드 태그 클라우드 배치.<br>• **실시간 자동완성 개선**: '추천 검색어를 찾는 중...' 문구 제거, 입력 시 등록 제품 DB 즉시 검색 매칭, [브랜드명] + 제품명 표시 및 키워드 하이라이트, 클릭 시 제품 상세 즉시 이동, 빈 상태("일치하는 등록 제품이 없어요.") 처리.<br>• **H-10 요청 등록**: 기획/프로모션 수식어가 제거된 순수 상품명(`clean_name`) 컬럼 추가 및 데이터 적재 요청을 J, M에게 전달.<br>• 전체 226개 테스트 100% 통과. | `.\.venv\Scripts\python -m pytest` (226 통과) | 작업 완료 | **J, M**: H-10 요청 (product 테이블 및 products.csv에 순수 상품명 clean_name 컬럼 추가) 확인 부탁 |
| 12-15 | M-19·M-20·M-21·J-3 처리: 성분 아카이브 S-09·S-10 연동, 원료적 효능(태그 B) 및 근거 펼치기, 고시 성분 28개 기준 화면설계서 동기화 | `frontend/features/ingredients/search.html`<br>`frontend/features/ingredients/detail.html`<br>`frontend/features/home/home.html`<br>`frontend/features/products/search.html`<br>`frontend/features/products/detail.html`<br>`frontend/common/components/comparison_table.html`<br>`docs/planning/02_screen-design.md` | • **성분 아카이브(M-19)**: S-09 성분 검색/목록 및 S-10 성분 상세 템플릿 연동, 홈 화면 `featured_ingredients` 카드 바인딩, 탐색 모드 성분 결과 및 제품 카드 매칭 성분("○○ 포함") 뱃지 표기.<br>• **원료적 효능 태그 B(J-3, M-20)**: 제품 상세 및 비교 표에 `general_tags` 및 연구 요약(`evidences`) 아코디언 구현, 기능성 태그에 SPF/PA 및 식약처 보고번호 표시 연동.<br>• **기능성 고시 성분 28개 기준(M-21)**: 화면설계서 및 비교 표 식약처 주성분 기준 28개 성분 🟣 하이라이트 동기화 완료.<br>• 전체 226개 테스트 100% 통과. | `.\.venv\Scripts\python -m pytest` (226 통과) | PR 생성 | **M, J**: J-3, M-19, M-20, M-21 요청 사항 반영 완료 확인 및 요청함 '끝남' 정리 부탁 |
| 12-15 | 통합분석 서브탭 상단 여백/패딩 압축(-6px 마진, 8px 패딩) 및 마이메뉴 카드 세로 슬림화(52px) | `frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css` | • **통합분석 상단 여백 불균형 해소**: `.analysis-subnav`의 서브탭 버튼 내부 상단 패딩(12px→8px) 및 네비게이션 상단 마진(`margin-top: -6px`) 적용으로 로고와의 간격을 타 탭(홈·화장대·마이아카이브)과 시각적으로 완전히 일치시킴.<br>• **전체 화면 상단 여백 밀착화**: 홈·화장대·통합분석·마이아카이브 상단 `.page` 패딩을 0px로 밀착.<br>• **마이 아카이브 메뉴 카드 슬림화**: `menu-card-compact` 최소 높이를 76px에서 52px로 축소.<br>• 전체 225개 테스트 100% 통과. | `.\.venv\Scripts\pytest -q` (225 통과) | 미커밋 | 없음 |
| 12-15 | 제품 탐색 상단 브랜드 로고/여백 제거 및 헤더 정상 위치 보정, 우측 상단 홈 링크 아이콘화 | `frontend/assets/css/responsive.css`<br>`frontend/base.html` | • **제품 탐색 상단 여백 및 중복 로고 제거**: 상세/하위 화면(`.app-shell-detail .brand-strip`)에서 모바일 브랜드 스트립이 숨겨지도록 `display: none !important;` 보강하여 불필요한 좌측 로고 및 상단 여백 문제 해결.<br>• **우측 상단 홈 아이콘 교체**: 서브 화면 헤더 우측 '홈' 텍스트를 직관적인 홈 SVG 아웃라인 아이콘(22×22px, `header-home`)으로 교체하여 시각적 완성도 및 터치 사용성 개선.<br>• 전체 225개 테스트 100% 통과. | `.\.venv\Scripts\pytest` (225 통과) | 미커밋 | 없음 |
| 12-15 | 홈 탭 QA 개선 (제품 카드 중복 테두리 제거, 검색창 실시간 자동완성 패널 추가, 스크롤 방향에 따른 하단 탭 숨김/노출) | `frontend/assets/css/app.css`<br>`frontend/features/home/home.html`<br>`frontend/base.html` | • **제품 카드 중복 테두리 제거(HOME-07)**: `.home-card-img-wrap`의 `border: 1px solid #ECEEF2`를 제거하고 배경색 `#F8FAFC`로 정리하여 이중 박스 시각적 중복 해소.<br>• **홈 검색창 자동완성 및 진입 연동(HOME-03, HOME-09)**: 홈 검색창에 250ms 디바운스 실시간 자동완성 드롭다운 패널 연동 (`/api/products/suggest`), 키보드 화살표/Enter/Esc 제어 및 폼 제출 보완.<br>• **스크롤 방향에 따른 하단 탭 숨김/노출(HOME-04)**: 아래 스크롤 시 `.bottom-tab`을 `translate(-50%, 100%)`로 부드럽게 숨기고 위 스크롤 또는 최상단(<=60px) 복귀 시 재노출 처리. 플로팅 탑 버튼 위치도 동기화.<br>• 전체 225개 테스트 100% 통과. | `.\.venv\Scripts\pytest` (225 통과) | 미커밋 | **M**: 홈 검색 자동완성 및 하단 탭 스크롤 인터랙션 프론트 반영 완료 |
| 12-15 | 식약처 기능성 정보(Track A) 검증 완료(verified) 데이터만 조회하도록 정책 반영, 제품 검색 내 성분 칩 섹션 및 상세/비교표 SPF·PA·보고번호 연동 | `backend/features/ingredients/repository.py`<br>`backend/features/products/repository.py`<br>`frontend/features/products/search.html`<br>`frontend/features/products/detail.html`<br>`frontend/common/components/comparison_table.html`<br>`tests/features/ingredients/test_ingredient_archive.py`<br>`tests/features/products/test_products.py` | • **식약처 기능성 정보 Track A 정책 반영**: `ingredients/repository.py`(`select_track_a`) 및 `products/repository.py`(`select_active_ingredient_texts`)의 조회 조건을 `verification_status = 'verified'`로 엄격화하여 검증 완료 데이터만 조회 보장.<br>• **UI 연동**: 제품 검색(`search.html`) 탐색 모드 시 성분 검색 결과 칩 섹션 및 매칭 성분 뱃지 연동, 제품 상세(`detail.html`) 및 비교 표(`comparison_table.html`) 기능성 태그에 SPF/PA 및 식약처 보고번호 표시 연동.<br>• **테스트 및 검증**: 성분/제품 Track A 단위 테스트 보강 및 전체 225개 회귀 테스트 100% 통과. | `.\.venv\Scripts\python -m pytest` (225 통과) | 커밋 완료 | **공통**: Track A 식약처 기능성 정보는 `verified` 데이터만 조회하도록 통일 완료 |
| 12-15 | 전체 배경색 흰색(#FFFFFF) 통일 및 주요 카드/박스 연회색(#FAFAF9) 반전, 홈 검색창 슬림화/우측 버튼 배치, 화면 우측 하단 플로팅 탑 버튼(Scroll-to-Top) 구현 | `frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/features/home/home.html`<br>`frontend/base.html` | • **배경/카드 색상 반전**: 전체 배경을 흰색(#FFFFFF)으로 통일하고, 카드/박스 내부 배경을 연회색(#FAFAF9)으로 반전하여 시각적 깊이감 및 가독성 개선 (PC 상단 바 그라데이션 제거 및 흰색 통일).<br>• **홈 레이아웃 및 여백 최적화**: 상단 여백 축소(`padding-top: 4px`), 섹션 간격(22px), 배너/푸터 여백 정돈으로 불필요한 빈 공간 제거.<br>• **홈 검색창 슬림화**: 높이 42px로 축소, 돋보기 검색 버튼을 우측 끝으로 배치하여 한 손 조작 및 자연스러운 타이핑 UX 구현.<br>• **플로팅 탑 버튼**: 화면 200px 스크롤 시 우측 하단 노출, 최상단 스무스 스크롤, 터치/클릭 후 포커스 고정 방지(blur) 및 누를 때(`:active`)만 파란색 포인트 피드백 적용.<br>• 전체 225개 테스트 100% 통과. | `.\.venv\Scripts\pytest -q` (225 통과) | Push 완료 | 없음 |
| 12-15 | 하단 탭 구분선(border-top) 복원, 상단 브랜드 헤더 하단선 제거 및 햄버거 아이콘 크기(20px) 일치화 | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`docs/planning/02_screen-design.md`<br>`tests/features/home/test_home_header.py` | • **햄버거 아이콘 크기 일치화**: 홈 헤더 햄버거 메뉴(`.home-hamburger-btn svg`) 크기를 하단 탭 아이콘과 동일한 20×20px 및 `stroke-width: 1.7`로 조정 (터치 타깃 44×44px 유지).<br>• **하단 탭 상단 구분선 복원**: `.bottom-tab` `border-top: 1px solid #ECEEF2;` 정상 복원 (56px 슬림 높이, 아이콘 20px, 48×48px 터치 타깃 유지).<br>• **상단 헤더 하단선 제거**: 상단 '뷰티 아카이브' 브랜드 헤더 직하단 구분선(`.brand-strip`, `.brand-strip-home` `border-bottom: none;`) 제거하여 로고와 본문 간 매끄러운 일체감 구현 (PC `.app-shell .bottom-tab` border 동기화).<br>• 화면설계서 동기화 및 단위 테스트 100% 통과. | `.\.venv\Scripts\pytest` (46 통과) | Push 완료 | 없음 |
| 12-15 | S-09·S-10 최종 보완: 성분 정의·배합목적 분리('기원 및 정의' 행 이동), 트랙 A 추정 정보 안내 문구 추가 및 식약처 기능성 검증상태 전수확인 | `frontend/features/ingredients/detail.html`<br>`frontend/assets/css/app.css`<br>`tests/features/ingredients/test_ingredient_archive.py`<br>`docs/team/H_프론트엔드.md` | • **성분 정의와 배합목적 분리**: `detail.html` 성분 상세에서 `kcia_definition`을 배합목적 영역에서 성분 기본 정보 영역의 '기원 및 정의' 행(`.definition-row`)으로 이동. 배합목적 영역은 실제 `formulation_purposes`만 노출(없을 경우 안내 처리). `app.css`에 `.definition-row` 반응형 스타일 추가.<br>• **추정 정보 안내 문구 추가**: 트랙 A 식약처 보고 기능성 영역에 `is_estimated` 존재 시 법적 성격 안내 문구("추정 표기는 제품 보고 내용을 바탕으로 연결한 결과이며, 식약처가 해당 성분의 기능성을 별도로 인정했다는 의미는 아닙니다.") 표시 및 `.track-estimated-notice` 스타일 추가.<br>• **식약처 기능성 검증 상태 확인**: DB 및 시드 데이터(`functional_claims.csv`) 전수 조사(총 1,423건 100% verified, 확정 56건, 추정 1,367건)로 미검증 정보 노출 없음 확인. repository 쿼리 필터 추가 건은 M과 협의 사항으로 정리.<br>• **테스트**: 성분 정의 분리 및 추정 안내 문구 단위 테스트 2건 추가, 전체 225개 테스트 100% 통과 유지. | `.\.venv\Scripts\python -m pytest` (225 통과) | Push 완료 | **M**: 트랙 A 기능성 정보는 현재 전수 verified(100%) 상태이나, 향후 미검증 데이터 대비 repository 쿼리 `is_verified` 필터 동기화 여부 검토 요청 |
| 12-15 | 홈 배너 인디케이터 카드 내부 일체화 및 CSS 캐시 갱신(?v=20261215-01)으로 제품 카드 뱃지 반영 | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css` | • 피그마 시안(Frame.png) 기준: 배너 인디케이터 도트 위치를 카드 바깥 하단에서 배너 카드 내부 좌측 하단(`bottom: 14px; left: 20px`)으로 일체화하고 카드 하단 여백 및 비활성 도트 색상 정돈.<br>• `base.html` 스타일시트 캐시 버전을 `?v=20261215-01`로 갱신하여 브라우저에서 올리브영 스타일 반투명 카테고리 뱃지가 즉시 노출되도록 브라우저 캐시 무효화 완료.<br>• 전체 225개 테스트 100% 통과 유지. | `.\.venv\Scripts\pytest` (225 통과) | Push 완료 | 없음 |
| 12-14 | 올리브영·화해 스타일 하단 탭 내비게이션 슬림화 및 상단 구분선 제거 (높이 56px·border-top 제거·하단 밀착·간격 2.5px) | `frontend/assets/css/app.css`<br>`docs/planning/02_screen-design.md`<br>`tests/features/home/test_home_header.py` | • 하단 탭 세로폭(높이)을 56px로 슬림화하고 상단 구분선(`border-top: none;`)을 제거하여 화면 하단에 가볍고 일체감 있게 밀착.<br>• 내부 패딩(`padding: 2px 0 3px`) 및 간격(`gap: 2.5px`)으로 시각적 무게 중심 하단 안정화.<br>• 아이콘 20px, 선두께 1.7px, 라벨 10.5px, 4개 탭 균등 분할 및 48×48px 최소 터치 타깃 100% 보존.<br>• 단위 테스트 9개 통과. | `.\.venv\Scripts\pytest` (9 통과) | Push 완료 | 없음 |
| 12-14 | 홈 화면(S-00-H) 둘러보기 카드 이미지 우측 하단 올리브영 스타일 반투명 카테고리 뱃지 적용 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`tests/features/home/test_home_header.py` | • 홈 둘러보기 카드 이미지 래퍼(`.home-card-img-wrap`) 우측 하단에 컴팩트 반투명 뱃지(`.home-card-img-badge`, `rgba(31, 33, 32, 0.68)` + blur) 적용.<br>• 실제 유효 카테고리(`p.category`) 데이터 존재 시에만 조건부 렌더링 (가짜 정보 배제).<br>• 타 화면 공통 카드 격리 유지 및 전체 223개 테스트 100% 통과. | `.\.venv\Scripts\pytest` (223 통과) | Push 완료 | 없음 |
| 12-14 | 화면설계서 v4.4 최신화 (성분 아카이브 S-09·S-10, 태그 B 근거·SPF/PA/보고번호, 고시 성분 기준 갱신 - M-19, M-20, M-21, J-3) | `docs/planning/02_screen-design.md`<br>`docs/team/H_프론트엔드.md` | • 화면설계서 v4.4 갱신: S-09(성분 아카이브) 및 S-10(성분 상세) 사양 신설(8-13, 8-14, M-19).<br>• 제품 간 비교 표(S-03-1) 내 태그 B(원료적 효능) 검토 완료(verified) 항목 및 문헌 근거(evidences) 아코디언·SPF/PA/보고번호 반영(M-20, J-3).<br>• 기능성 고시 성분 식약처 주성분 기준(28개) 동기화(M-21, 공통규칙 2.5).<br>• 요청함 H-7 '끝남' 정리 완료. | `.\.venv\Scripts\pytest` (220 통과) | 미커밋 | **M, J**: M-19, M-20, M-21, J-3 화면설계서 v4.4 및 요청함 반영 완료 |
| 12-14 | 성분 아카이브(S-09, S-10) 화면 구현, 카테고리 필터링 및 트랙 A·B 상세 연동 (M-19) | `frontend/features/ingredients/search.html`<br>`frontend/features/ingredients/detail.html`<br>`backend/features/ingredients/*`<br>`tests/features/ingredients/test_ingredient_archive.py` | • 성분 검색/목록(search.html) 및 상세(detail.html) 신규 템플릿 구현.<br>• 카테고리 칩 필터(전체, 기능성, 알레르기, 오일류) 및 상세 CAS 번호, 트랙 A 보고 내역, 트랙 B(verified) 문헌 근거 아코디언 연동.<br>• 전체 220개 테스트 100% 통과. | `.\.venv\Scripts\pytest` (220 통과) | PR 생성 | **M, J**: M-19 성분 조회 화면 및 트랙 A·B 상세 연동 완료 |
| 12-14 | 하단 탭 네비게이션 최종 시안 반영 (Outline SVG 4종, 68px/Safe Area 분리, #356AE6/#858B95) | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`frontend/features/profile/me.html` | • 최종 시안 기준 미니멀 Outline SVG 4종(홈, 화장대, 통합 분석, 마이 아카이브 프로필) 교체.<br>• 네비게이션 콘텐츠 높이 68px 고정 및 기기별 Safe Area 인셋 별도 분리 적용.<br>• 4개 탭 97.5px 균등 분할(flex: 1, width: 25%), 아이콘 22px, 텍스트 11px, 간격 5px 정렬 최적화.<br>• 활성 색상 #356AE6, 비활성 색상 #858B95, 상단 보더 #ECEEF2 적용 및 기존 텍스트 밑줄 제거.<br>• 기존 라우트/키보드 감지 동작 100% 보존 및 전체 220개 테스트 통과. | `.\.venv\Scripts\pytest` (220 통과) | PR 생성 | **공통**: 하단 네비게이션 최종 시안 규격 반영 완료. 기존 라우트 계약 및 기능 변경 없음. |
| 12-14 | S-00-H 홈 화면 성분 아카이브 영역 실제 성분 데이터 연동 및 UI 검수 완료 | `frontend/features/home/home.html`<br>`tests/features/products/test_products.py`<br>`docs/team/H_프론트엔드.md` | • 성분 아카이브 섹션에 `featured_ingredients` 실제 데이터 바인딩 및 상세(`/ingredients/{id}`) 이동 연동.<br>• 성분 아카이브 빈 상태(Empty State) 및 전체 보기(`/ingredients`) 링크 추가.<br>• 제품 탐색, 검색, 카테고리 칩 등 홈 화면 전반 UI 검수 완료.<br>• 전체 216개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (216 통과) | PR 생성 | **M**: 홈 성분 아카이브 실제 데이터 연동 확인 완료 (H-8 완료) |
| 12-14 | 태그 B 원료적 효능 문헌 근거 템플릿 연동, 홈 검색창 UI 개선 및 develop 동기화 | `frontend/features/products/detail.html`<br>`frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`frontend/features/products/search.html`<br>`backend/features/products/pages.py`<br>`docs/planning/02_screen-design.md`<br>`충돌이력.md`<br>`docs/team/H_프론트엔드.md` | • 제품 상세(detail.html): 태그 B 원료적 효능(`general_tags`) 문헌 근거(`evidences`) 아코디언 및 PubMed 논문 링크 연동 완료.<br>• 홈 검색창/상세 복귀/자동완성 UI 개선 및 '선케어' 칩 버그 수정.<br>• `origin/develop` 최신화 및 충돌 해결(`충돌이력.md` 기록 완료).<br>• 전체 213개 테스트 100% 통과. | `.\.venv\Scripts\pytest -q` (213 통과) | PR 생성 | **M, J**: 태그 B 원료적 효능 문헌 근거(`evidences`) 템플릿 연동 및 최신본 충돌 해결 완료 |
| 12-14 | 홈 검색창 UI 개선, 검색 상태·스크롤 복원, 자동완성 안정화 및 '선케어' 칩 검색 버그 수정 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`backend/features/products/pages.py`<br>`frontend/features/products/detail.html`<br>`frontend/features/products/search.html`<br>`tests/features/products/test_search_ux.py` | • 홈 검색창: 좌측 장식용 돋보기 제거, 우측 원형 검색 버튼(모바일 32px/PC 34px) 통합 및 수직 중앙 정렬, 높이 최적화(모바일 44px/PC 48px).<br>• 검색 상태 및 스크롤 복원: 상세 이동 시 current_url을 back_url 파라미터로 안전하게 전달(오픈 리다이렉트 차단 검증), 동일 origin 복귀 시 브라우저 히스토리 및 직전 스크롤 위치 복원.<br>• 자동완성: 2글자 이상 입력 제한, 250ms 디바운스 표준화, 한글 IME 조합 중 요청 차단, 비동기 시퀀스 관리로 이전 응답 덮어쓰기 방지.<br>• 추천 검색어: '선케어' 칩에서 키워드 필터 제거(Option A 반영)하여 suncare 카테고리 124건 정상 노출.<br>• UX 테스트 2건 추가 및 전체 212개 테스트 100% 통과. | `.\.venv\Scripts\pytest -q` (212 통과) | 미커밋 | 없음 |
| 12-14 | 제품 검색 화면 가로 분할 및 검색창/카테고리 칩/결과 그리드 레이아웃 버그 보완 | `frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/base.html`<br>`frontend/features/products/search.html` | • `.search-form`의 `display: flex`(row) 간섭으로 검색창·카테고리 칩·결과 그리드가 가로로 쪼개지던 문제 수정 (`flex-direction: column; width: 100%;`).<br>• `.btn-search-action`, `.category-chip` 크기/패딩 고정(`!important` 및 `box-sizing: border-box`)으로 외부 버튼 스타일 상속 간섭 차단.<br>• `base.html`의 CSS 버전 쿼리 파라미터 갱신(`?v=20261214-02`)으로 브라우저 정적 캐시 즉시 무효화 적용.<br>• 제품 관련 34개 테스트 및 전체 186개 테스트 100% 통과. | `.\.venv\Scripts\pytest tests\features\products\` (34 통과) | PR 생성 | **공통**: 제품 검색 모바일 화면 분할 깨짐 버그 수정 및 브라우저 캐시 무효화 갱신 완료 |
| 12-14 | 태그 B(원료적 효능) 표시 결정 찬성 및 백엔드 요청(H-9) 등록 | `docs/planning/06_tag-b-display.md`<br>`docs/team/H_프론트엔드.md` | • 06_tag-b-display.md 5장 결정 기록 4개 항목 H 전원 찬성(👍) 반영 (1번 항목 3명 합의 완료).<br>• H 문서 5장 요청함에 H-9 등록(M에게 5장 찬성 공유 및 후속 API/명세 준비 요청).<br>• 전체 168개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (168 통과) | Push 완료 | **M**: H-9 확인 부탁 (태그 B 5장 결정 전원 👍 반영) |
| 12-14 | 백엔드 요청(H-8) 및 연동 정리 문서 내 EWG 등급 항목 삭제 정정 | `docs/team/H_프론트엔드.md`<br>`frontend/docs/홈_UIUX개선및성분아카이브연동정리_v1.0.md` | • 성분 아카이브 백엔드 요청(H-8 상세) 및 보고서 스키마 정의에서 임의로 기재되었던 `EWG 등급(ewg_grade)` 항목 완전 삭제.<br>• 식약처 고시 기능성 여부, 알레르기 유발 주의 성분, 배합 목적 등 프로젝트 원칙에 부합하는 객관적 사실 데이터 규격만 유지.<br>• 전체 168개 테스트 100% 통과 유지. | `.\.venv\Scripts\pytest.exe` (168 통과) | 미커밋 | **M**: H-8 성분 상세 요청에서 EWG 등급 제외 확인 부탁 |
| 12-14 | 제품 검색 UX 및 모바일 2열 그리드 개선 | `frontend/features/products/search.html`<br>`frontend/common/_macros.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/docs/제품검색_모바일UX개선_v1.0.md` | • 검색 4가지 상태(초기 차분한 상태, 250ms 디바운스 자동완성 드롭다운, 모바일 2열 쇼핑 그리드 결과, 로딩/빈 상태) 명확히 분리.<br>• 좁은 인라인 드롭다운 대신 검색창 하단 가로 스크롤 카테고리 칩 바 구현.<br>• 모바일 2열 그리드 제품 카드(여백 없는 비율 유지 사진, 2줄 말줄임 제목, 가격/용량) 및 제자리 AJAX "+ 화장대에 추가"(토스트 알림, 중복 클릭 방지, 화장대에 있어요 전환) 적용.<br>• 비교 바구니 중복 UI 제거(상단 고정 바구니 단일화).<br>• 기존 네비게이션 및 API 계약 100% 호환 유지 및 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | PR 생성 | **모두**: 검색 자동완성·카테고리 칩 바·모바일 2열 쇼핑 그리드 및 제자리 화장대 추가 반영 |
| 12-14 | 홈 화면 헤더 로고 좌측 정렬 및 브랜드 심볼 원 오버랩 규격 로딩창 기준 동기화 | `frontend/assets/css/responsive.css`<br>`frontend/assets/img/brand/symbol/beauty-archive_symbol.svg`<br>`frontend/assets/img/brand/symbol/symbol_layered.svg`<br>`frontend/assets/img/brand/logo/beauty-archive_logo.svg`<br>`frontend/common/components/splash.html` | • 모바일 홈 화면 헤더 브랜드 로고/워드마크 좌측 정렬(`justify-content: flex-start`) 적용.<br>• 브랜드 심볼 원 오버랩 규격을 로딩창 화면(`start.html` / 화면설계서 7-7) 기준(65×43px, 원 지름 43px, 중심 거리 22px, 22:21:22 황금비율 오버랩)으로 동기화.<br>• 헤더/레이아웃 심볼 표시 크기(`width: 32px; height: 26px;`)는 늘리지 않고 기존 크기 유지.<br>• 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 커밋 완료 | **공통**: 홈 화면 헤더 로고 좌측 정렬 및 심볼 원 오버랩 로딩창 규격 일치화 완료 |
| 12-14 | 전체 제품 사진 여백 제거 및 칸 맞춤(cover) 규격 적용 | `frontend/assets/css/app.css`<br>`docs/planning/02_screen-design.md` | • 제품 사진이 상자보다 작아 보이던 문제 수정: 불필요한 안쪽 패딩 제거 및 `object-fit: cover` 적용으로 바깥 칸에 사진을 꽉 채움.<br>• 홈 추천 카드, 화장대/검색/루틴분석 공통 제품 카드, 제품 상세 사진에 일관 적용하고 깔끔한 흰색 바탕 및 은은한 테두리(`#ECEEF2`) 추가.<br>• 화면설계서(7-2 제품 카드, v4.2) 동기화 및 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 커밋 완료 | **공통**: 전체 제품 카드 및 홈 둘러보기 사진 칸 맞춤 스타일 개선 완료 |
| 12-14 | 홈 화면(S-00-H) 분석 기능 바로가기 카드 UI 개편 및 브랜드 공식 컬러 적용 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css` | • 첨부 시안 기반 상단 텍스트, 중앙 대형 일러스트 그래픽 박스, 하단 풀 너비 CTA 버튼 레이아웃 적용.<br>• 브랜드 공식 컬러(제품 비교: 블루 #356AE6·#EEF3FE, 루틴 분석: 퍼플 #766691·#F4EDF8) 일관 적용.<br>• 모바일(480px 이하) 2열 그리드 반응형 최적화 및 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 미커밋 | **공통**: 홈 화면 분석 기능 바로가기 카드 신규 시안 적용 완료 |
| 12-14 | 홈 화면 배너 인디케이터 좌측 모서리 클리핑 버그 수정 및 레이아웃 정돈 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css` | • 캐러셀 슬라이드 전용 뷰포트 컨테이너(`.home-carousel-viewport`) 신설하여 부모의 `overflow: hidden` 및 `border-radius: 20px`에 의해 인디케이터 도트가 둥글게 잘리던 문제 완전 해소.<br>• 인디케이터 패딩을 `padding: 0 20px`로 조정하여 배너 카드 내부 콘텐츠(제목/버튼) 시작선과 수직 일치시키고 4개 점 모두 온전하게 노출 보장.<br>• 전체 167개 테스트 100% 통과 유지. | `.\.venv\Scripts\pytest.exe` (167 통과) | 미커밋 | **공통**: 홈 화면 배너 하단 인디케이터 모서리 잘림 버그 수정 완료. |
| 12-14 | 홈 화면 분석 기능 바로가기 카드 시안 기반 대형 일러스트 및 하단 버튼 형태로 개편 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css` | • 첨부 시안 기반으로 제품 비교 및 루틴 분석 카드 상단 소형 아이콘 제거.<br>• 카드 중앙/하단에 전용 대형 벡터 그래픽 박스(제품 비교: 로션보틀⇄교환아이콘⇄크림자, 루틴 분석: 1~4단계 점선 루틴 보틀) 신설.<br>• 카드 하단 전폭 라벤더 필 스타일 CTA 버튼([비교하러 가기 >], [분석하러 가기 >]) 배치.<br>• 모바일 반응형 규격 최적화 및 전체 167개 테스트 100% 통과 유지. | `.\.venv\Scripts\pytest.exe` (167 통과) | 미커밋 | 없음 |
| 12-14 | 홈 화면 배너 캐러셀 자동 전환 적용, 정지 버튼/기능 제거 및 인디케이터 정돈 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css` | • 피그마 시안 및 사용자 피드백 반영: 배너 캐러셀 하단의 정지/재생 버튼 마크업 및 JS 토글 로직 완전 제거.<br>• 배너 콘텐츠 4.5초 주기 매끄러운 자동 롤링(auto-scroll) 적용. 터치 스와이프 및 도트 클릭 시에도 자동 전환 안정적 지속.<br>• 하단 인디케이터 도트를 좌측 정렬(피그마 CTA 버튼 하단 기준)로 깔끔하게 정돈하고 CSS 클래스 최적화.<br>• 전체 167개 테스트 100% 통과 유지. | `.\.venv\Scripts\pytest.exe` (167 통과) | 미커밋 | **공통**: 홈 화면 상단 배너 캐러셀 자동 롤링 전면 적용 및 불필요한 컨트롤 제거 완료. |
| 12-14 | 홈 화면(S-00-H) UI/UX 개선: A안 검색, 4대 배너 캐러셀, 분석 바로가기, 성분 아카이브 오연동 수정, 카테고리별 둘러보기 리스트 구현 | `frontend/base.html`<br>`frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/docs/홈_UIUX개선및성분아카이브연동정리_v1.0.md` | • 헤더 우측 중복 검색·프로필 제거 및 중앙 통합 검색창 단일화(A안 확정).<br>• 4대 배너 캐러셀(제품탐색/성분아카이브/제품비교/루틴분석), 5초 자동전환, 일시정지 버튼, 스와이프, 키보드/호버 일시정지, 모션감소 대응.<br>• 분석 기능 바로가기(제품 비교 /analysis?tab=compare, 루틴 분석 /analysis) 2열 대칭 카드 배치.<br>• 성분 아카이브 /analysis 오연동 원천 차단 및 연동 대기/성분 정보 준비 중 상태 명시.<br>• 카테고리별 둘러보기 01~05 세로 리스트 구현.<br>• 브랜드 공식 컬러(#356AE6 등) 유지 및 390px 모바일 터치 타깃 48dp 최적화.<br>• 전체 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 미커밋 | **공통**: 홈 화면 UI/UX 개선 및 성분 아카이브 오연동 수정 완료. 백엔드 API 계약 유지. M에게 성분 사전 라우트 신설 요구사항 전달. |
| 12-15 | 상단 구분선 제거, 제품 탐색 검색창 디자인 홈과 통일, 카테고리 칩 여백 축소 및 검색 결과 개수 표시 | `frontend/assets/css/app.css`<br>`frontend/features/products/search.html`<br>`frontend/features/ingredients/search.html` | • 모든 탭 및 상세 상단 헤더(.page-header, .analysis-subnav) 하단 구분선(border-bottom) 제거.<br>• 제품 탐색 검색창을 홈 화면 검색창과 동일한 완전 둥근 필 모양(height: 42px, border-radius: 9999px, #FAFAF9/테두리 1px) 및 원형 돋보기/지우기 버튼으로 통일.<br>• 카테고리 칩 바와 본문 검색 결과 사이 여백 축소(상단 마진 및 패딩 밀착).<br>• 제품 및 성분 검색 결과 타이틀 옆에 총 건수(예: 22개) 강조 표시.<br>• 전체 225개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (225 통과) | 작업 완료 | **공통**: 상단 구분선 제거 및 검색창·결과 UI 통일 완료 |
| 12-15 | 제품 탐색 성분 동의어 검색·접기/펼치기 UI 및 정밀 매핑 구현 | `backend/features/ingredients/service.py`<br>`backend/features/products/pages.py`<br>`backend/features/products/repository.py`<br>`frontend/features/products/search.html`<br>`tests/features/products/test_search_ux.py` | • 제품 탐색 화면 내 접이식 성분 검색 결과 섹션 및 토글 컨트롤(`성분 더 보기 →` / `성분 접기`) 구현.<br>• 성분 동의어/이명(`common_names.csv` 및 INCI/영문명) 검색 칩 노출 및 선택 시 표준 성분 기반 엄격 필터링 연동.<br>• 나이아신(id 1279)과 나이아신아마이드(id 7)의 비동일성 유지 및 기존 2열 그리드·카테고리 필터 보존.<br>• 전체 226개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (226 통과) | 작업 완료 | **공통**: 제품 탐색 성분 동의어 검색 및 접이식 UI 구현 완료 |
| 12-14 | 홈 화면(S-00-H) 상단 헤더 공식 영문 워드마크(B 핑크/A 블루) 노출 및 화면설계서 v4.1 반영 | `frontend/assets/css/responsive.css`<br>`frontend/base.html`<br>`docs/planning/02_screen-design.md` | • 모바일 홈 상단 바에서 심볼 원 옆에 공식 워드마크 SVG(B 핑크 #FFA3A1 / A 블루 #769FE5) 노출 처리.<br>• 화면설계서 v4.1 동기화.<br>• 전체 167개 테스트 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 커밋 완료 | **공통**: 홈 화면 모바일 헤더 영문 로고 노출 반영 완료 |
| 12-14 | 홈 화면(S-00-H) HOME.png 기반 레이아웃 개선 및 중복 카테고리 리스트 정리 | `frontend/features/home/home.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css` | • HOME.png 기반 상단 필 검색창, 메인 배너, 5대 카테고리 벡터 아이콘, 가로 스크롤 제품 둘러보기 및 성분 아카이브 구현.<br>• 브랜드 기존 컬러(#356AE6 등) 유지 및 하단 중복 카테고리 리스트 제거.<br>• 전체 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 커밋 완료 | **공통**: 홈 화면 UI 개선 완료. 백엔드 API 및 라우트 계약 100% 유지됨 |
| 12-13 | 태그 B(J-3) PM 검토 결과 공유(H-7 등록) | `docs/team/H_프론트엔드.md` | • 태그 B(원료적 효능) MVP 노출 보류 및 기존 '준비 중' 유지, 루틴 분석 미포함 결정 요청함(H-7) 등록.<br>• J(데이터) 신규 매핑 보류, M(백엔드) API 보류 정책 유지 요청. | - | 커밋 완료 | **J, M**: H-7 확인 부탁 (태그 B MVP 보류) |
| 12-13 | M-11·M-9 처리: 화면설계서 v4.0 동기화 및 제품 상세·비교 표 고도화 | `docs/planning/02_screen-design.md`<br>`frontend/features/products/detail.html`<br>`frontend/common/components/comparison_table.html`<br>`frontend/assets/css/app.css` | • 화면설계서 v4.0: S-00-H(홈)·S-01-2(제품 상세) 추가 및 2·6·7·8장 메인/화장대 구조 분리 정리.<br>• 제품 상세: 향료 표기(공통규칙 2.5.2 준수: 무향료 추정 배제) 수정 및 오일류 4줄 상태 카드 반영.<br>• 비교 표: 향료 원문명, 오일류 4줄 행, 전성분 기능성(🟣 보라 굵게)/공통(🟡 노랑 배경) 강조 및 범례 반영.<br>• 전체 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | 머지 완료 | **M**: M-11, M-9, M-15 반영 완료 확인 부탁 |
| 12-13 | M-16·M-17·M-18·M-9 처리: 루틴 분석 결과 새 기준(기능성 중복 상단·공통 성분 접기), 루틴 분석 #2·#3 화면(replace.html·검색 버튼·비교 표 연동), 화면설계서 충돌 및 버전 정리(v4.0) | `docs/planning/02_screen-design.md`<br>`frontend/features/analysis/result.html`<br>`frontend/features/analysis/replace.html`<br>`frontend/features/analysis/home.html`<br>`frontend/features/products/search.html`<br>`docs/team/H_프론트엔드.md` | • M-18: 화면설계서 상단 및 변경 이력 내 `<!-- 충돌확인필요 -->` 제거, 문서 버전 v4.0으로 최신화.<br>• M-16: 루틴 분석 결과 화면(S-02)을 결정표 J1/API spec v2.5 기준으로 전면 개편. 겹치는 기능성(`functional_overlap`) 상단 배치, 공통 성분 `<details>` 접기 처리, 4종 히어로 문구 및 v0.1.0 레거시 안내 처리.<br>• M-17: 루틴 분석 #2·#3(Must M10) 화면 구현. `replace.html` 신규 제작(루틴 선택 → 단계 선택), 검색 카드에 [이 제품으로 바꿔 분석하기] 버튼 연동, 통합 분석 홈 루틴 카드에 [바꿔서 분석하기] 링크 추가, 결과 화면에 #2 새 루틴 및 #3 A vs B 비교 표 컴포넌트(`comparison_table.html`) 연동.<br>• M-9·M-11: 비교 표 오일류 4줄, 향료 원문 표기, 전성분 하이라이트(🟣/🟡) 및 제품 상세 향료 표기 문구 정합성 재점검 완료.<br>• DB 리빌드(`build_db.py`) 및 전체 167개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (167 통과) | PR 생성 | **M**: M-9, M-11, M-16, M-17, M-18 요청 사항 프론트엔드 및 화면설계서 전면 반영 완료. 확인 후 PR 머지 부탁 |
| 12-13 | M-12·M-15 처리: 이름 통일(루틴 분석·제품 간 비교) 및 오일류 4줄(비교 표·상세) 반영, 05 결정 기록 H 찬성(👍) 완료 | `docs/planning/05_analysis-rule-comparison.md`<br>`docs/planning/02_screen-design.md`<br>`frontend/common/components/comparison_table.html`<br>`frontend/features/products/detail.html`<br>`frontend/features/analysis/home.html`<br>`frontend/features/profile/start.html`<br>`frontend/assets/css/app.css` | • 05_analysis-rule-comparison.md 5장 결정 기록 H 칸 4개 👍 찬성 완료 (M 의견 일치).<br>• M-12 반영: 탭 이름은 '통합 분석', 기능 이름은 '루틴 분석 #1·#2·#3' 및 '제품 간 비교'로 화면설계서(8-8, 8-8-1 등) 및 템플릿 문구 전면 통일.<br>• M-15 반영: 제품 간 비교 표 및 제품 상세 화면에 오일류 4줄(`oil`, `essential_oil`, `silicone`, `solubilizer`) 렌더링 및 누락 시 예외 안내 처리. 화면설계서 S-01-2, S-03-1 사양 갱신.<br>• 비교 표 향료 원문 표기, 전성분 기능성(🟣)/공통(🟡) 하이라이트 및 범례 표기 반영.<br>• DB 리빌드(`build_db.py`) 및 전체 160개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (160 통과) | PR 생성 (#42) | **M**: 요청 사항(M-9, M-10, M-11, M-12, M-15) 프론트엔드 템플릿 및 화면설계서 반영 완료. 확인 부탁 |
| 12-13 | M-10 처리: 시작 화면 카카오 버튼 동의 후에만 연동 및 로그인 후 /home 이동 | `frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md` | • 카카오 로그인 클릭 시 필수 동의 2종(`agree_terms`, `age_confirmed`) 직접 체크 후에만 로그인 진행되도록 보완.<br>• 미체크 시 STEP 2 동의 화면 유도, 체크 시 `POST /start` 비회원 생성 후 `/auth/login/kakao?return_to=/home` 이동.<br>• STEP 2 동의 화면 내 [카카오로 동의하고 시작하기] 활성화 연동.<br>• 화면설계서 v3.9 8-1 동기화 및 전체 147개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (147 통과) | 미커밋 | **M**: M-10 확인 부탁 |
| 12-13 | 홈 화면 신설 및 하단 4개 탭 IA 개편 프론트엔드 구현, 백엔드 M API 변경 요청(H-6) 등록 | `frontend/features/home/home.html`<br>`frontend/features/products/detail.html`<br>`frontend/features/products/search.html`<br>`frontend/base.html`<br>`frontend/common/_macros.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/docs/홈_백엔드API변경요청서_v1.0.md`<br>`docs/team/H_프론트엔드.md` | • 홈 화면(S-00-H) 및 제품 상세(S-01-2) 신규 템플릿 제작 및 카테고리 칩, 둘러보기 피드 연동.<br>• 하단 4개 탭(홈, 화장대, 통합 분석, 마이 아카이브) 개편 및 상단 일반 검색 진입점(/search?purpose=explore) 분리.<br>• 백엔드 M에게 전달할 API/라우트 변경 요청서 작성 및 요청함(H-6) 등록.<br>• 최신 develop 브랜치 무충돌 병합 및 전체 127개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (127 통과) | Push 완료 | **M**: H-6 백엔드 API 및 라우트 변경 요청 확인 부탁 |
| 12-13 | S-04 내 기록(History) 화면·API 구현 및 MUST 전수 검증 | `backend/features/analysis/*`<br>`frontend/features/analysis/history.html`<br>`tests/features/analysis/test_history.py`<br>`docs/reports/MUST_VERIFICATION_AND_SHOULD_S04_REPORT.md` | • S-04 내 기록 화면(/history) 및 최근 50개 목록/삭제 API 연동.<br>• MUST 요구사항 전수 검증 및 종합 보고서 작성 완료.<br>• 전체 127개 테스트 100% 통과. | `.\.venv\Scripts\pytest.exe` (127 통과) | Push 완료 | **M**: 내 기록 화면 및 API 검토 요청 |
| 12-13 | 마이아카이브(/me) 네비게이션 메뉴 카드 컴팩트 UI 개선 및 규격 최적화 | `frontend/assets/css/app.css`<br>`frontend/features/profile/me.html`<br>`docs/planning/02_screen-design.md`<br>`frontend/docs/마이메뉴_컴팩트UI개선_v1.0.md` | • 마이아카이브(/me) 단순 이동 메뉴 카드(내 화장대, 개인정보 처리방침, 로그아웃) 컴팩트화(`.menu-card-compact`: min-height 76px, padding 14px 20px, border-radius 18px, margin-bottom 14px).<br>• M3 터치 타깃 표준 충족 아이콘 컨테이너(48×48px) 통일 및 개인정보 처리방침 보호 쉴드 SVG 아이콘 추가.<br>• 프로필 요약 카드(.me-card) 및 전체 삭제(.danger-menu)의 시각적 위계 100% 보존.<br>• 화면설계서 v3.8 8-3-1 동기화 및 프론트엔드 보고서(`마이메뉴_컴팩트UI개선_v1.0.md`) 작성 완료. | `.\.venv\Scripts\pytest.exe` (121 통과) | Push 완료 | **공통**: 단순 네비게이션 메뉴 카드 컴팩트화 완료. 기존 디자인/비주얼 및 기능 100% 보존 |
| 12-13 | UI 컴포넌트 규격 안드로이드 M3(48dp)·올리브영 UX 최적화 및 보고서 작성 | `frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md`<br>`frontend/docs/UI컴포넌트_사이즈감사및최적화_v1.0.md` | • Android Material Design 3 접근성(48dp) 및 올리브영 UX 패턴 기반 컴포넌트 감사 및 최적화.<br>• 검색 돋보기 버튼 48×48px, 카테고리 셀렉트 48px, 상단 뒤로가기/홈 48×48px 확장.<br>• 소형 아웃라인 버튼 가상 터치 영역(`::after` 48×48px) 부여, 체크박스 행 최소 높이 48px 보장, 모달 닫기 버튼 44×44px 터치 영역 부여.<br>• 화면설계서 v3.7 9-3절 동기화 및 산출물 보고서(`frontend/docs/UI컴포넌트_사이즈감사및최적화_v1.0.md`) 작성 완료. | `.\.venv\Scripts\pytest.exe` (121 통과) | Push 완료 | **공통**: 주요 버튼 및 검색창 터치 타깃 48dp 최적화 완료. 기존 디자인/비주얼 100% 보존 |
| 12-13 | 모바일 가상 키보드 활성화 시 하단 내비게이션 및 액션바 숨김 공통화 | `frontend/base.html`<br>`frontend/assets/css/responsive.css` | • 프로필 입력, 제품 검색 등 모바일 가상 키보드 활성화 시 하단 4개 탭 및 고정 액션바가 키보드 위로 함께 밀려 올라오는 문제 개선.<br>• `base.html`: `isMobile` 및 `isEditable` 판별 기반 공통 키보드 감지 스크립트 작성 (`focusin`/`focusout`/`click` 및 `visualViewport` resize 연동). 활성화 시 `document.body`에 `keyboard-open` 토글 및 입력창 부드러운 중앙 스크롤(`scrollIntoView`) 보장.<br>• `responsive.css`: `@media (max-width: 899px)` 조건 하에 `body.keyboard-open .bottom-tab`, `body.keyboard-open .bottom-action-bar`를 `display: none !important`로 제어하여 레이아웃 깨짐/들뜸 원천 차단. 입력 필드에 `scroll-margin` 72px 적용.<br>• 키보드 닫힘 시 탭 및 고정 버튼 원래 위치로 즉시 복원. | `.\.venv\Scripts\pytest.exe` (121 통과) | 커밋 완료 | **공통**: 전체 입력 화면 공통 레이아웃에 모바일 키보드 최적화 적용 완료. 화면별 개별 스크립트 작성 불필요. |
| 12-13 | 화면설계서 v3.7 로딩 워드마크 풀네임 원칙 및 BA 모노그램 가이드 반영 | `docs/planning/02_screen-design.md` | • 7-7 로딩 화면: Beauty Archive 풀네임 유지 원칙(신규 사용자 브랜드 각인 및 무단차 전환) 추가.<br>• 9-1 로고·심볼: BA 모노그램(`beauty-archive_monogram.svg`) 추가 및 소형 영역(앱 아이콘, 공유 워터마크, 프로필 아바타 등) 역할 분담 가이드 반영.<br>• 화면설계서 버전 v3.7 갱신. | 미실행 (문서 작업) | 커밋 완료 | **공통**: 로딩 화면 워드마크 원칙 및 BA 모노그램 활용 가이드 화면설계서 v3.7 반영 완료 |
| 12-13 | 전 템플릿 인라인 스타일 제거 및 app.css 클래스화 | `frontend/assets/css/app.css`<br>`frontend/features/**/*.html` (8개 템플릿) | • 8개 HTML 템플릿 내 남아 있던 임시 인라인 스타일(총 86건) 전면 제거.<br>• 여백 유틸리티(`u-mt-*`, `u-mb-*` 등) 및 컴포넌트 전용 클래스(`login-guide-*`, `me-*`, `privacy-*` 등)를 `app.css`로 일원화.<br>• 전체 템플릿 내 잔여 인라인 스타일 0건 달성. | `.\.venv\Scripts\pytest.exe` (121 통과) | 커밋 완료 | **공통**: 전 템플릿 인라인 스타일 정리 완료. 신규 마크업 작성 시 `app.css` 클래스 참조 필수 |
| 12-12 | H 작업 산출물 전용 폴더(`frontend/docs/`) 신설 및 보고서 이동 | `docs/team/H_프론트엔드.md`<br>`frontend/docs/` | • 3-1절에 산출물 기본 저장 경로(`frontend/docs/`) 명시.<br>• 기 작성 보고서([회원관리_회원비회원정책반영_v1.0.md](../../frontend/docs/회원관리_회원비회원정책반영_v1.0.md))를 `frontend/docs/`로 이동 완료. | `.\.venv\Scripts\pytest.exe` (121 통과) | Push 완료 | **M**: H 전용 산출물 문서가 `frontend/docs/`에 관리됨을 공유 (PR 머지 시 참고) |
| 12-12 | 회원·비회원 차별화 정책 및 In-place Upgrade 회원 전환 구현 | `backend/common/auth.py`<br>`backend/common/errors.py`<br>`backend/features/auth/*`<br>`backend/features/profile/*`<br>`frontend/features/auth/*`<br>`frontend/features/profile/*`<br>`docs/*`<br>`tests/*` | • In-place Upgrade 구현 (신규 가입 시 guest `app_user` 레코드를 member로 승격, `user_id` 보존으로 화장대/루틴/동의일시 일체 보존).<br>• 기존 회원 로그인 시 비회원 데이터 병합 없이 격리 유지.<br>• 비회원 핵심 기능 전면 보장 및 피부 프로필 회원 전용화(Should, 403 `MEMBER_ONLY` 및 `/auth/login-guide` 리다이렉트).<br>• 마이아카이브(`/me`) 3-State 프로필 카드 및 회원 로그아웃 구현.<br>• 온보딩 약관 동의 후 화장대(`/vanity`) 직행 반영.<br>• 관련 기준 문서(MVP범위, 공통규칙, API명세서, 화면설계서 v3.7) 최신화 및 전체 121개 테스트 100% 통과.<br>• 산출물 보고서 [회원관리_회원비회원정책반영_v1.0.md](../../frontend/docs/회원관리_회원비회원정책반영_v1.0.md) 작성 완료. | `.\.venv\Scripts\pytest.exe` (121 통과) | Push 완료 | **M**: In-place Upgrade 백엔드 로직 및 API 명세 동기화 확인 요청 (H-4)<br>**J**: DB 스키마 및 시드 데이터 변경 없음 공유<br>**[PM 판단 필요]**: 실제 상용 OAuth Client ID/Secret 발급 및 배포 환경 환경변수 주입 방안 수립 |
| 12-12 | AI/IDE 분석 및 작업 결과 파일 작성 규칙 추가 (H 전용) | `docs/team/H_프론트엔드.md` | • 3-1절 신설: IDE/AI가 H의 분석 또는 작업 결과를 파일로 작성할 때 지켜야 할 규칙(Markdown 형식, 파일명 명명 규칙, 상단 메타데이터, 필수 구분 항목, 코드 변경 여부, 미검증 사항 표시 등)을 문서화. | 미실행 (문서 작업) | Push 완료 | 없음 (H 전용 규칙) |
| 12-12 | 비회원 온보딩 플로우 2단계 분리 (STEP 1 기능소개 → STEP 2 이용동의) 및 화면설계서 v3.6 반영 | `frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md`<br>`docs/team/H_프론트엔드.md` | • `start.html`: 단일 온보딩을 DOM 기반 2단계 독립 화면으로 분리 (`#step1Screen`: 기능 소개 카드 3종, 비의료 경고 안내, '시작하기' CTA / `#step2Screen`: 필수 약관 3종 개별 체크박스, 전체 동의 토글, '동의하고 시작하기' CTA). 단계 간 뒤로가기 및 전환 JS 구현. 백엔드 `POST /start` 연동 규격(`agree_terms`, `age_confirmed`, 쿠키 생성) 유지.<br>• `02_screen-design.md`: 2장 화면 목록, 2-6 온보딩 플로우, 8-1 상세 사양을 v3.6으로 동기화. | `.\.venv\Scripts\pytest.exe` (113 통과) | Push 완료 | **M**: 백엔드 `POST /start` 규격 유지됨. 공통규칙(4.3·부록 A) 및 API 명세서(5장 S-00) 플로우 설명 동기화 요청 (요청함 H-3)<br>**[PM 판단 필요]**: 온보딩 2단계 분리에 따른 비회원 유입 이탈률 모니터링 정책 및 선택 약관(마케팅 등) 추가 시 동의 UI 확장성 검토 |
| 12-12 | 시작 화면 SNS 간편 로그인 하단 원복 및 구분선 수직 정렬 보정 | `frontend/features/profile/start.html` | • `start.html`: 상단에 임시 배치했던 SNS 간편 로그인 섹션을 사용자 경험 표준에 맞춰 하단으로 재배치. 구분선(divider)과 '또는' 텍스트 간 flexbox 세로 중앙 정렬 스타일 보정(`align-items: center`, 여백 조정). | 미실행 (화면 레이아웃/스타일 보정) | Push 완료 | **공통**: UI 레이아웃 미세 보정으로 백엔드/데이터 연동 영향 없음.<br>**[PM 판단 필요]**: 소셜 로그인(Kakao, Naver 등) 정식 구현 시점(MVP 이후 과제) 및 백엔드 연동 플로우 설계 방향 검토 |
| 12-12 | 스플래시 로딩 애니메이션 모션·위치 정제 및 화면설계서 v3.5 동기화 | `frontend/common/components/splash.html`<br>`frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md` | • `splash.html`, `start.html`: 원 심볼 분리(Unfold) 모션 지속 시간을 0.9초에서 1.05초로 연장하고 감속 곡선(`cubic-bezier(0.16, 1, 0.3, 1)`) 적용 (전체 로딩 1.1초 유지). 워드마크 밑라인이 세로 중앙선에 안착하도록 `translateY(-95px)` 오프셋 보정.<br>• `02_screen-design.md`: 7-7 로딩·스플래시 스펙 v3.5 갱신. | 미실행 (브라우저 인터랙션 확인) | Push 완료 | **공통**: 로딩 애니메이션 시간 및 감속 곡선 조정 완료.<br>**[PM 판단 필요]**: 저사양 모바일 기기에서의 CSS 키프레임 애니메이션 렌더링 성능 및 프레임 드랍 여부 검측 기준 수립 |
| 12-12 | 시작 화면 CTA 및 둘러보기 버튼 계층 구조 개편 | `frontend/features/profile/start.html` | • `start.html`: '로그인 없이 둘러보기' 버튼에 차분한 소프트 그레이(#F3F4F6) 스타일을 적용하여 주요 액션(Primary CTA)과 보조 액션(Secondary Action) 간의 시각적 위계 명확화. | 미실행 (스타일 변경) | Push 완료 | **M**: 비회원 시작 버튼 구조 및 문구 변경 공유.<br>**[PM 판단 필요]**: 둘러보기 클릭 시 온보딩(약관동의) 진입 단계와의 연결 정책 확정 |
| 12-12 | 시작 화면 인라인 스크립트 Jinja2 템플릿 태그 파싱 오류 수정 | `frontend/features/profile/start.html` | • `start.html`: `<script>` 태그 내 Jinja2 구문 충돌 및 파싱 에러를 유발하던 따옴표 및 변수 참조 구문 교정. | `.\.venv\Scripts\pytest.exe` (113 통과) | Push 완료 | 없음 (스크립트 오류 교정) |
| 12-12 | 브랜드 대표 색상 팔레트 및 주 액션 버튼 색상 전면 갱신, SVG 에셋 동기화 | `frontend/assets/css/app.css`<br>`frontend/features/profile/start.html`<br>`frontend/common/components/splash.html`<br>`frontend/assets/img/brand/**` (SVG 5종)<br>`docs/planning/02_screen-design.md` | • `app.css`: `:root` 색상 변수 갱신(핑크 코랄 `--color-brand-pink: #FFA3A1`, 스카이 블루 `--color-brand-blue: #769FE5`, 오버랩 `--color-brand-overlap: #766691`, 주 액션 버튼 `--color-primary: #356AE6`).<br>• SVG 브랜드 에셋 5종에 새로운 공식 HEX 코드 반영.<br>• `start.html`, `splash.html`: 신규 브랜드 색상 및 버튼 스타일 일괄 적용.<br>• `02_screen-design.md`: 9장 스타일 가이드 브랜드 색상표 v3.4로 갱신. | `.\.venv\Scripts\pytest.exe` (113 통과) | Push 완료 | **모두**: 브랜드 공식 컬러 팔레트가 확정되었으므로 향후 신규 컴포넌트 제작 시 CSS 변수(`var(--color-primary)` 등) 참조 필수.<br>**[PM 판단 필요]**: 브랜드 대표 색상의 웹 접근성(명도 대비) 점검 및 WCAG AA 기준 충족 여부 확인 |
| 12-11 | **[M 대행]** 제품 추가와 루틴 관리 분리 | `frontend/features/vanity/vanity.html`<br>`frontend/features/vanity/add.html`<br>`docs/planning/02_screen-design.md` | • 화장대 단일 화면에 혼재되어 있던 제품 추가 플로우를 전용 화면(`add.html`)으로 분리하고, 화장대 본 화면은 보유 루틴 관리에 집중하도록 재구성. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **모두**: 분리된 화면설계서 v3.3 확인 완료. M 대행 후 H 브랜치(`feature/work_H`) 동기화 완료 |
| 12-11 | **[M 대행]** 모바일/PC 반응형 레이아웃 및 상단·하단 내비게이션 정리 | `frontend/base.html`<br>`frontend/assets/css/responsive.css`<br>`frontend/assets/css/app.css` | • 모바일은 심볼/타이틀/내 정보 1줄 및 하단 탭 내비게이션, PC는 상단 흰색 바와 넓은 본문 구조로 반응형 미디어 쿼리 구축. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **모두**: 모바일/PC 레이아웃 기준 화면설계서 7-1, 9장 확인 필요 |
| 12-11 | **[M 대행]** 카드·버튼 반복 스타일 컴포넌트화 및 불필요한 장식 문구 축소 | `frontend/assets/css/app.css`<br>`frontend/features/analysis/*.html`<br>`frontend/features/vanity/*.html` | • 컴포넌트별 반복 인라인 스타일 정리, 장식용 영문/소개 문구 축소, 법적 고지(동의·데이터 누락·분석 한계 안내)는 온전히 유지. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **모두**: 필수 고지 사항 및 소셜 로그인 UI 유지 확인 |
| 12-11 | **[M 대행]** 카테고리 필터 인라인화, 상품 즉시 검색 및 한글 조합 처리 | `frontend/features/products/search.html`<br>`backend/features/products/pages.py` | • 검색창 내부 카테고리 드롭다운 통합, 입력 즉시 검색 및 한글 IME 조합 완료(`compositionend`) 처리, AbortController 기반 이전 요청 취소 적용. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **모두**: 별도 검색 모달 없이 인라인 드롭다운으로 결과 노출 |
| 12-11 | **[M 대행]** 하위 화면 홈/뒤로가기, 검색 페이징, 비교 선택 보존 보완 | `frontend/features/products/search.html`<br>`frontend/features/analysis/compare.html`<br>`frontend/features/profile/me.html` | • 하위 화면 뒤로가기 경로 보완, 검색 페이징 시 쿼리 스트링 유지, 비교 선택 상태 보존 및 회원 탈퇴 취소 경로 안정화. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **M**: 검색 복귀 URL 내부 경로 검증 로직 확인 완료 |
| 12-11 | **[M 대행]** 구현 코드와 문서(화면설계서 v3.3, API 명세서 v1.8, 공통규칙) 정밀 대조 | `docs/planning/02_screen-design.md`<br>`docs/02_api-spec.md`<br>`docs/01_공통규칙.md`<br>`docs/planning/01_mvp-scope.md`<br>`README.md` | • 실제 구현된 화면 동작/수치와 화면설계서 v3.3 및 관련 기준 문서 동기화, 누락된 사양 보완. | 미실행 (문서 동기화 작업) | 머지 완료 | **모두**: 최종 설계 기준은 화면설계서 v3.3 |
| 12-11 | **[M 대행]** 전체 회귀 테스트 실행 및 브라우저 화면 검수 | `tests/features/analysis/*`<br>`tests/features/products/*`<br>`tests/features/vanity/*` | • 신규 반응형 화면 및 이동 경로 관련 테스트 코드 보강 및 전체 테스트 세트 검증. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **M**: 서버 코드 검토 완료. 실제 모바일 기기 키보드/안전 영역 검수는 남음 |
| 12-11 | 화면설계서 컴포넌트 가이드 매핑 및 API 명세서·공통규칙 동기화 | `docs/planning/02_screen-design.md`<br>`docs/02_api-spec.md`<br>`docs/01_공통규칙.md`<br>`docs/team/H_프론트엔드.md` | • Atlassian 및 Material Design 가이드 적용 위치 화면설계서 명시, 화면 주소별 백엔드 파라미터 및 연결 상태 정리. | 미실행 (문서 작업) | 머지 완료 | **M**: 요청함 H-1 문서 반영 완료 공유 (추가 서버 코드 검토 대기) |
| 12-11 | 상단 브랜드 바 레이아웃 분리 및 4개 탭 헤더 정리, 화면설계서 v2.7 반영 | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`docs/planning/02_screen-design.md` | • 상단 브랜드 바(흰색 배경, 좌측 워드마크)와 메인 타이틀 분리, 4개 탭의 중복 소개 문구 제거. | 미실행 (브라우저 시각 검수) | 머지 완료 | **모두**: 기능 및 탭 구조 유지. Safari 크로스 브라우징 시각 검수 필요 |
| 12-11 | 화면설계서 v2.6 스타일 기준 및 확정 규칙 정리 | `docs/planning/02_screen-design.md` | • 오버랩 심볼 및 중첩 스타일 수치 기준 명시, 사용자 지정 방향과 현재 코드 임시 수치 분리 정의. | 미실행 (문서 작업) | 머지 완료 | **모두**: CSS 수치 최종 디자인 승인 대기 |
| 12-11 | 전 화면 UI 스타일 통일 및 하단 4개 탭 내비게이션 구축 (화면설계서 v2.5) | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`frontend/features/profile/me.html`<br>`docs/planning/02_screen-design.md` | • 하단 4개 탭(화장대, 통합 분석, 제품 간 비교, 내 정보) 고정 내비게이션 바 구축, 내 프로필 분리 및 공통 테마 적용. | `.\.venv\Scripts\pytest.exe` (108 통과) | 머지 완료 | **M**: H-1 API 명세/공통규칙 동기화 및 서버 코드 검토 요청 |
| 12-11 | 스플래시 로딩 애니메이션 Unfold 모션 속도 조정 및 화면설계서 v2.6 반영 | `frontend/common/components/splash.html`<br>`docs/planning/02_screen-design.md` | • Unfold 애니메이션 속도를 1.5초에서 2.0초로 감속, 화면 전환 대기 시간을 2.1초로 세부 조정. | 미실행 (애니메이션 튜닝) | 머지 완료 | 없음 (인터랙션 조정) |
| 12-11 | S-00 시작 화면 주 CTA 버튼 문구 변경 | `frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md` | • CTA 문구를 "비회원으로 바로 시작하기"에서 "로그인 없이 시작하기"로 변경하여 진입 장벽 완화. | 미실행 (문구 변경) | 머지 완료 | 없음 |
| 12-11 | S-00 시작 화면 로고 전개 모션 구현 및 액션 색상 적용 | `frontend/features/profile/start.html`<br>`frontend/assets/css/app.css` | • BA 심볼에서 Beauty Archive 로고 텍스트가 자연스럽게 펼쳐지는 CSS 트랜지션 및 SNS 구분선 확장 애니메이션 구현, 피그마 액션 색상(#4F46E5) 전역 적용. | 미실행 (CSS/모션 작업) | 머지 완료 | 없음 |
| 12-11 | 로딩 심볼 규격 피그마 동기화 및 오버랩 초기 애니메이션 구현 | `frontend/common/components/splash.html`<br>`frontend/assets/css/app.css` | • 심볼 크기 43x43px 규격화, 초기 중앙 완전 오버랩 상태에서 3개 원이 방사형으로 분리되는 키프레임 애니메이션 구현. | 미실행 (애니메이션 구현) | 머지 완료 | 없음 |
| 12-11 | M-7 반영: S-00 시작 화면 약관 동의 연계 및 개인정보 처리방침 쿠키 조항 추가 | `frontend/features/profile/start.html`<br>`frontend/features/profile/privacy.html`<br>`docs/planning/02_screen-design.md` | • S-00 시작 화면에 기능 소개 및 필수 약관 직접 체크 UI(이용약관, 개인정보, 만 14세 이상) 연계, `privacy.html`에 ⑤ 쿠키 수집 안내 조항 추가. | `.\.venv\Scripts\pytest.exe` (113 통과) | 머지 완료 | **M**: M-7 요청 반영 완료 통보 및 상태 '끝남' 갱신 요청 (요청함 H-2) |
| 12-11 | 스플래시 오버랩 블렌딩 모드 사양 명시 및 스타일 동기화 | `frontend/common/components/splash.html`<br>`frontend/features/profile/start.html`<br>`docs/planning/02_screen-design.md` | • 원형 심볼 교차 영역에 `mix-blend-mode: multiply` 블렌딩 스타일 적용, 혼색 원리를 화면설계서 7-7에 명시. | 미실행 (CSS 작업) | 머지 완료 | **모두**: 심볼 겹침은 multiply 혼색 원리 적용 공유 |
| 12-11 | M-6 반영: 내 화장대 루틴 5단계 카드 Jinja2 스코프 필터링 수정 | `frontend/features/vanity/vanity.html` | • 루틴 5단계(클렌징/토너/세럼/크림/선케어) 제품 목록 렌더링 시 Jinja2 loop 스코프 변수 참조 누락 오류 수정. | `.\.venv\Scripts\pytest.exe` (통합 테스트 통과) | 머지 완료 | **M**: M-6 수정 완료 및 루틴 5단계 정상 노출 공유 |
| 12-11 | 피그마 화면 스크린샷 보관 디렉토리 및 화면별 구조 세분화 | `frontend/assets/img/figma/**/.gitkeep`<br>`frontend/assets/img/figma/README.md` | • 화면별(S-00~S-04, 공통) 피그마 스크린샷 저장 폴더 체계 생성 및 안내 README 작성. | 미실행 (정적 자산 폴더 생성) | 머지 완료 | 없음 |
| 12-11 | S-00 스플래시 로딩 및 로그인 단일 HTML 구현, 공식 슬로건 반영 | `frontend/features/profile/start.html`<br>`frontend/common/components/splash.html`<br>`docs/planning/02_screen-design.md` | • 스플래시 화면과 로그인 화면을 단일 HTML 내 시간차 전환 구조로 구현, 공식 슬로건 적용 및 초기 백엔드 연동 폼 구성. | 미실행 (초기 화면 구성) | 머지 완료 | **M**: 초기 간주동의 규격 연동 공유 (이후 M-7 직접 체크로 발전) |
| 12-11 | M-3·M-4 반영: 공통 레이아웃 틀 및 핵심 템플릿 5종 1차 구현 | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`frontend/common/_macros.html`<br>`frontend/features/profile/start.html`<br>`frontend/features/profile/profile.html`<br>`frontend/features/profile/privacy.html`<br>`frontend/features/vanity/vanity.html`<br>`frontend/common/components/confirm.html`<br>`frontend/common/components/error.html` | • 공통 베이스 레이아웃(`base.html`), 전역 CSS 기초 변수 세팅, 제품 카드/배지 공통 매크로(`_macros.html`), 시작/프로필/화장대/확인/오류 기본 화면 템플릿 작성. | `.\.venv\Scripts\pytest.exe` (기본 렌더링 확인) | 머지 완료 | **M**: 1차 템플릿 구현 완료 공유 |
| 12-11 | M-2 처리: 브랜드 로고 및 심볼 파일 위치 검증 | `frontend/assets/img/brand/` (경로 확인) | • 저장소 내 공식 브랜드 로고 및 심볼 SVG 에셋 위치 경로 파악 및 컴포넌트 참조 경로 확정. | 미실행 (경로 확인) | 머지 완료 | 없음 |
| 12-19 | 메인 홈 헤더 Beauty Archive 로고 텍스트 전환 및 B(핑크)/A(블루) 컬러·가독성 개선 | `frontend/base.html`<br>`frontend/assets/css/app.css`<br>`frontend/assets/css/responsive.css`<br>`tests/features/home/test_home_header.py` | • 메인 홈 화면 상단 워드마크를 기존 SVG 이미지에서 실제 텍스트(`brand-wordmark-text`)로 전환하여 모바일 다운스케일 번짐 원천 차단.<br>• 브랜드 시그니처 B(`--brand-pink: #FFA3A1`) 및 A(`--brand-blue: #769FE5`) 컬러 및 Pretendard 800 볼드 타이포그래피 적용.<br>• 타 헤더 타이틀 및 심볼(35x23px)과 균형을 이루는 18px(소형 모바일 16px) 폰트 크기 일치화.<br>• 홈 헤더 및 전체 회귀 테스트 320건 100% 통과. | `.\.venv\Scripts\pytest.exe` (320 통과) | PR 생성 완료 | **M**: 메인 홈 헤더 텍스트 로고 개선 및 PR 확인 부탁 |
| 12-19 | S-00 시작 화면 약관 동의 체크박스 간격 및 UI 미세 조정 | `frontend/features/profile/start.html` | 약관 동의 바텀시트의 체크박스 항목 간의 padding, margin, gap 값을 줄여 더 밀도 있게 보이도록 CSS 미세 조정. | 미실행 | 머지 완료 | 없음 |
| 12-19 | 프로필 페이지 (마이 아카이브) 비회원 상태 UI 개편 | `frontend/features/profile/me.html` | 마이 아카이브 페이지의 헤더 영역을 새 브랜드 로고와 함께 재구성하고, 프로필 카드 및 리스트 메뉴의 스타일을 제공된 시안에 맞춰 업데이트함. | 미실행 | 머지 완료 | 없음 |
| 12-19 | 마이 아카이브(/me) 퀵 스탯 위젯 추가, 활동 관리 메뉴 보강 및 홈·탐색 탭과의 좌우 패딩 일치화 | `frontend/features/profile/me.html`<br>`frontend/assets/css/app.css` | • 마이 아카이브 상단 퀵 스탯 위젯(내 화장대·분석 기록 바로가기) 및 내 활동 관리 섹션 신설.<br>• 비회원 쿠키 임시 보관 주의 안내 배너 추가 및 닉네임 유무별 기본 타이틀 정비.<br>• `.page-content` 중첩 패딩 제거 및 `.me-container` 적용으로 홈·탐색 탭과 좌우 여백(20px/32px) 완벽 일치화.<br>• 프로필 단위/통합 테스트 35건 100% 통과. | `.\.venv\Scripts\pytest.exe` (35 통과) | PR 생성 대기 | **공통**: 마이 아카이브 화면 UI/UX 개선 및 탭 간 레이아웃 패딩 일관성 확보 완료 |
| 12-19 | J-3, J-9, M-19, M-20, M-21, M-24 처리 완료 (성분 조회 화면 S-09/S-10, 순수 상품명 `clean_name`, 태그 B, 고시 성분 28개 화면 반영 및 점검) | `frontend/features/ingredients/*`<br>`frontend/features/products/*`<br>`frontend/features/analysis/*`<br>`docs/planning/02_screen-design.md` | • **J-3·M-20**: 태그 B(원료적 효능) 결정사항 및 상세/비교 화면 연동 완료.<br>• **J-9·M-24**: 순수 상품명(`clean_name`) 검색 자동완성·결과 반영 완료.<br>• **M-19**: 성분 조회/상세(S-09, S-10) 및 홈 성분 아카이브 카드 연동 완료.<br>• **M-21**: 기능성 고시 성분 28개 기준 화면설계서 및 배치 점검 완료.<br>• 회귀 테스트 339개 100% 통과. | `.\.venv\Scripts\python -m pytest` (339 통과) | PR #111 반영 | **J, M**: J-3, J-9, M-19, M-20, M-21, M-24 프론트엔드 반영 완료 확인 부탁 (각자 요청함 '끝남' 갱신 요청) |
| 12-19 | 최근 검색어 칩 텍스트 좌측 잘림(clipping) 수정 및 말줄임표(ellipsis) 정렬 보정 | `frontend/assets/css/app.css` | • `<button>` 기본 `text-align: center`로 인해 긴 검색어 말줄임(`text-overflow: ellipsis`) 시 첫 글자 좌측이 잘려 나가던 문제 수정.<br>• `.recent-chip-text`에 `text-align: left`, `direction: ltr`, `display: inline-block`, `max-width: 220px` 적용하여 항상 첫 글자부터 100% 온전하게 노출되고 우측 끝에서만 말줄임표(`...`) 처리되도록 보정.<br>• 전체 339개 테스트 100% 통과. | `.\.venv\Scripts\python -m pytest` (339 통과) | 작업 완료 | **공통**: 최근 검색어 칩 앞글자 잘림 현상 수정 완료 |
| 12-19 | 이브(EVE) 챗봇 위젯 UI/UX 5대 QA 스펙 리팩토링 및 레이아웃 최적화 | `frontend/common/components/eve_widget.html` | • **헤더 겹침 해소**: 모바일(360~390px) 구슬·버튼 겹침 문제를 CSS Grid(1fr auto 1fr) 및 팁 토글 퀵메뉴 이동([초기화]+[X] 2개 제한)으로 완전 해소.<br>• **Safe Area & 구슬 규격**: 헤더 구슬 64px(모바일 56px), 헤더 높이 96px(모바일 88px), 바운스 1.5px~-1.5px 대칭 및 safe-area-inset 적용.<br>• **배경/말풍선 대비 및 배지 통일**: 대화창 배경 `#F8F5F3`, 이브 말풍선 `#FFFFFF` + 테두리/그림자 분리, '이브' 배지 `#1F2120` 단일화.<br>• **인사말·추천 칩**: 인사말 명시 줄바꿈(`\n`) 적용, `이런 걸 물어볼 수 있어요` 가이드 라벨 추가, 칩 높이 35px 및 배지 24px 확장.<br>• **퀵메뉴 정비**: 미구현 항목 제거 및 제품명/성분명 검색 + `말걸기 팁 끄기/켜기` 토글 연동.<br>• 전체 회귀 테스트 339개 100% 통과. | `.\.venv\Scripts\pytest` (339 통과) | 커밋 완료 | **공통**: 이브 챗봇 UI 5대 QA 스펙 반영 및 모바일 뷰 최적화 완료 |
| 12-19 | 이브(EVE) 입력창 원형 버튼(+, 보내기) 정밀 기하학 보정 및 Q1~Q3 추천 칩 컬러 단일화 | `frontend/common/components/eve_widget.html` | • 입력창 `+` 버튼과 보내기 버튼에 `aspect-ratio: 1/1; flex: 0 0 38px; width: 38px; height: 38px; border-radius: 50%` 및 `padding: 0`을 적용하여 타원 왜곡 없이 완벽한 정원(1:1 원형)으로 렌더링되도록 수정.<br>• 추천 질문 칩 상단의 불필요한 가이드 텍스트/구분선을 제거하고, Q1~Q3 칩 배지 색상을 통일(`var(--pink-soft)` / `var(--pink-ink)`)하여 단정한 시각적 일관성 확보.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 입력 버튼 원형 보정 및 추천 칩 컬러 통일 완료 |
| 12-19 | 이브(EVE) 위젯 헤더 구분선 제거·스크롤 페이드아웃 적용 및 배경/사용자 말풍선 컬러 최적화 | `frontend/common/components/eve_widget.html` | • **헤더 페이드아웃 & 대칭 UI**: 헤더 `border-bottom` 제거, `pointer-events: none` 및 `linear-gradient` 페이드 배경 적용. 메시지 스크롤 영역에 `mask-image`를 적용해 상단 스크롤 시 자연스럽게 페이드아웃되도록 구현. 우측 상단 [초기화] 버튼을 퀵메뉴로 이동하고 X 버튼(38x38px 정원) 1개만 배치하여 좌우 완전 대칭 확립.<br>• **채팅창 본문 배경색**: `#F8F6F9`(연한 라벤더 화이트)로 부드럽게 조정 및 헤더 페이드 그라데이션 동기화.<br>• **사용자 말풍선 컬러**: `linear-gradient(135deg, #FFE9F1 0%, #FFD6E5 100%)`, 텍스트 컬러 `#1F2120`(Ink 1)으로 가독성·일관성 강화.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 헤더 페이드아웃 및 컬러 스펙 최적화 완료 |
| 12-19 | 이브(EVE) 상단 좌우 버튼 정원(1:1 원형) 보정 및 입력창 +버튼 아이콘 정중앙 일치화 | `frontend/common/components/eve_widget.html` | • 상단 좌측(☰) 및 우측(X) `.icon-btn`에 `flex: 0 0 38px; aspect-ratio: 1/1; border-radius: 50%` 고정 규격 적용으로 타원 왜곡 원천 차단.<br>• 입력창 좌측 `+` 버튼의 텍스트 폰트 기준선 편차를 해소하기 위해 기하학적 정중앙 SVG 크로스 아이콘으로 전환하고 원형 요소와 완벽한 정중앙 일치 보정.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 버튼 정원화 및 +아이콘 중앙 정렬 완료 |
| 12-19 | 이브(EVE) 눈 깜빡임 자연화(JS 랜덤 타이머·더블블링크·150ms 비대칭 모션) 및 상태별 모션 개선 | `frontend/common/components/eve_widget.html` | • **JS 랜덤 블링크 & 더블 블링크**: 고정 CSS 무한 루프를 해제하고 2400~5800ms 랜덤 간격 및 18% 확률의 더블 블링크(140ms 간격 연타) 스케줄러 구현으로 구슬 부유 애니메이션과 타이밍 독립화.<br>• **150ms 비대칭 깜빡임**: 빠른 감기(38%) → 미세 유지(52%) → 부드러운 개안(100%) 키프레임 적용.<br>• **상태별 모션 세분화**: 퍼플(분석 중) 상태 시 ±1.5px 생각 중 좌우 시선 모션 적용, 블루(답변 완료) 시 450ms 짧은 눈웃음 피드백 후 복귀.<br>• **접근성**: `prefers-reduced-motion: reduce` 시 깜빡임/바운스 완전 정지.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 눈 깜빡임 자연화 및 상태별 모션 세분화 완료 |
| 12-19 | J-11, M-25, M-26 확인 및 처리 완료 (챗봇 골든셋 23~30번 질문 검토, 루트 파일 정리 확인, 검색 시안 SVG 6개 삭제 동의) | `tests/features/chatbot/golden_set_qa.csv`<br>`frontend/assets/search-reference/` | • **J-11**: 챗봇 골든셋 23~30번 변형 질문(구어체·오탈자·영문·비교·조합·틀린전제·단정유도·구매지시 등) 검토 완료. 공통규칙 1.1 및 서비스 정책에 적합함 확인.<br>• **M-25**: 루트 디버그 파일 삭제 완료 확인 및 빈 화장대 시 `search` 버튼/동작 확인.<br>• **M-26**: `frontend/assets/search-reference/` SVG 6개는 화면·코드에서 미사용되므로 삭제에 동의함 (1번 선택). | 미실행 (문서/설계 검토) | 작업 완료 | **J, M**: J-11 검토 완료, M-25 확인 완료, M-26(1번: 삭제 동의) 전달 완료 |
| 12-19 | 이브(EVE) 하단 영역 투명 페이드 배경 동기화 및 Q1·Q2·Q3 추천 칩 배지 컬러 복구 | `frontend/common/components/eve_widget.html` | • 하단 칩/입력창 영역(`.chat__bottom`)의 단색 흰색 배경 및 border-top을 제거하고 상단 헤더와 대칭되는 `linear-gradient(to top, #F8F6F9 0%, rgba(248,246,249,0.92) 70%, rgba(248,246,249,0) 100%)` 투명 페이드 배경 및 pointer-events 최적화 적용.<br>• 추천 질문 칩 배경을 `#FFFFFF`로 선명하게 유지하고, Q1(핑크), Q2(퍼플: `#F0EAFF`/`#5B45A8`), Q3(블루: `#E5F1FF`/`#2C5E9E`) 배지 컬러 복구 완료.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 하단 배경 페이드 동기화 및 칩 컬러 복구 완료 |
| 12-19 | 이브(EVE) 채팅창 배경 단일 색상(#F8F6F9) 완전 통일 및 상단 방사형 그라데이션 제거 | `frontend/common/components/eve_widget.html` | • 대화창 바깥 컨테이너(`.chat`) 배경을 단일 라벤더 화이트(`#F8F6F9`)로 통일.<br>• 메시지 스크롤 영역(`.chat__messages`) 상단에 남아 있던 핑크 방사형 그라데이션(`radial-gradient`)을 제거하고 단일 `#F8F6F9`로 일치시켜 헤더·본문·하단이 하나의 일관된 배경색으로 보이도록 정돈.<br>• 챗봇 관련 테스트 39개 및 전체 회귀 테스트 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 대화창 배경색 단일 톤 통일 완료 |
| 12-19 | M-27 처리 완료: 이브(EVE) 위젯 서버 모드(`mode: 'auto'`) 전환, 되묻기 버튼(`pick_compare`·`pick_product`) 렌더링 및 `url` 바로가기 연동 | `frontend/common/components/eve_widget.html` | • **서버 자동 연동**: `EVE_CONFIG.mode`를 `'auto'`로 전환하여 `/api/health` 챗봇 상태에 따라 실제 서버 `/api/eve/chat`과 양방향 연동.<br>• **비교/제품 되묻기 버튼**: `ask_back` 응답 시 서버에서 전달되는 `actions[]` 중 `pick_compare`(비교 상대 제품) 및 `pick_product`(대상 제품) 버튼 목록(최소 48px 터치 영역, 디자인 시스템 4.2 준수) 렌더링. 클릭 시 `compare_product_id` 또는 `target_product_id`를 담아 자동 재질의 전송.<br>• **응답 URL 바로가기**: 서버가 전달하는 화이트리스트 `url` 기반으로 네비게이션 버튼 렌더링 및 페이지 이동 처리.<br>• 전체 382개 회귀 테스트 100% 통과 (381 passed, 1 skipped). | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **M**: M-27 프론트엔드 구현 및 서버 연동 완료 확인 부탁 (요청함 상태 '끝남' 갱신 요청) |
| 12-19 | 이브(EVE) 퀵메뉴 내 '대화 내용 검색' 기능 추가 및 일치 메시지 하이라이트/스크롤 연동 | `frontend/common/components/eve_widget.html` | • 상단 헤더 복잡도를 유발하지 않도록 하단 `+` 퀵메뉴 내 `대화 내용 검색` 항목 신설 (`.quickmenu__icon-search`: 블루 포인트).<br>• 클릭 시 입력창에 `검색: ` 자동 프리픽스 입력 및 포커스 처리. 키워드 제출 시 이전 대화 버블에서 해당 키워드를 역순 검색하여 매칭된 메시지로 부드럽게 스크롤 이동(`scrollIntoView`) 및 블루 펄스 테두리(`is-search-match`) 강조 애니메이션 제공.<br>• 미일치 시 안내 메시지 친절 노출 처리 및 전체 381개 회귀 테스트 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 퀵메뉴 내 이전 대화 검색 기능 구현 완료 |
| 12-19 | 이브(EVE) P0 UX 개선: 답변 원클릭 복사 버튼, 마크다운/불릿 서식 렌더러, 지능형 동적 후속 질문(Follow-up) 칩 연동 | `frontend/common/components/eve_widget.html` | • **답변 복사 버튼**: 답변 말풍선 우측 하단에 `[📋 복사]` 툴바 신설, 클릭 시 클립보드 복사 및 `복사됨 ✓` 1.8초 피드백 제공.<br>• **마크다운 서식**: `formatEveText()`를 통해 볼드(`**...**`) 및 불릿 리스트(`•`, `-`, `*`)를 구조화된 태그로 렌더링하여 줄글 가독성 대폭 향상.<br>• **동적 후속 질문 칩**: 답변 맥락(성분 중복/안전/비교 등)에 맞춰 3종 후속 질문 자동 추천 및 클릭 시 즉시 질의 연동.<br>• 챗봇 테스트 39개 및 회귀 테스트 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 P0 UI/UX 개선(복사·서식·후속 질문) 완료 |
| 12-19 | 이브(EVE) P1 UX 개선: 인라인 미니 제품/성분 카드 렌더링 및 원클릭 액션([비교 표 보기], [화장대 담기]) 연동 | `frontend/common/components/eve_widget.html` | • **인라인 미니 카드**: 제품/성분 추천 시 답변 말풍선 내에 브랜드·제품명·태그 배지가 포함된 미니멀 카드(`.eve-mini-card`) 자동 렌더링.<br>• **원클릭 액션 버튼**: `[📊 비교 표 보기]`(비교 탭 직행), `[🪞 화장대 담기]`(비동기 API 연동 및 `✓ 화장대에 담김` 피드백), `[📚 성분 사전]`(성분 상세 직행) 연동 완료.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 P1 인라인 미니 카드 및 원클릭 액션 구현 완료 |
| 12-19 | 이브(EVE) 추천 질문 칩 Q1~Q3 문구 최신화 및 백엔드 키워드 라우팅 정합성 보강 | `frontend/common/components/eve_widget.html`<br>`frontend/assets/data/eve_demo_mock_v1.json`<br>`backend/features/chatbot/service.py`<br>`tests/test_chatbot_mock.py`<br>`tests/features/chatbot/test_*.py` | • **Q1~Q3 추천 문구 개편**: Q1("내 제품 중에 나이아신아마이드 든 거 있어?"), Q2("이거, 내가 쓰는 앰플이랑 겹쳐?"), Q3("지루성 피부염이나 임산부도 써도 돼?")로 표시 및 실제 전송 문자열 일원화.<br>• **키워드 라우팅 보강**: `backend/features/chatbot/service.py` 내 화장대 질문 키워드 정규식(`VANITY_Q_RE`)에 `내 제품`, `내 화장품`, `내 거` 등을 추가하여 라우팅 정합성 100% 보장.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 추천 질문 Q1~Q3 문구 개편 및 라우팅 테스트 동기화 완료 |
| 12-19 | 이브(EVE) P2 UX 개선: 피부 프로필 맞춤 태그 연동, 답변 피드백(👍/👎) 버튼 및 화면 컨텍스트 칩 구현 | `frontend/common/components/eve_widget.html` | • **피부 프로필 맞춤 태그**: 사용자 피부 타입(`getUserSkinProfile()`)을 감지하여 성분/추천/주의 답변 시 말풍선 상단에 `✨ 복합성 · 민감성 맞춤 분석` 배지(`.eve-profile-tag`) 렌더링.<br>• **답변 피드백(👍/👎) 버튼**: 답변 하단 툴바에 미니멀한 좋아요/아쉬워요 버튼(`.eve-feedback-btn`)을 배치하고, 클릭 시 `감사해요 ✓` 시각적 반응 및 활성화 상태 토글 제공.<br>• **화면 동적 컨텍스트 칩**: 기존 상단 고정 날짜 칩을 화면별 동적 칩으로 교체 (내 화장대: `● 내 화장대 · 보유 N개 기준` 핑크 점 / 제품 상세: `● 제품 상세 · {제품명}` 블루 점 / 분석: `● 분석 · 선택 제품 N개 비교 중` 퍼플 점 / 홈·탐색: `● 홈/탐색 · 전체 1,689개 DB 기준` 핑크 점). 화면 전환 후 위젯 재오픈 시 대화 내역은 유지한 채 칩 문구와 화면별 추천 질문 자동 갱신.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 P2 개인화·피드백 기능 및 상단 화면 컨텍스트 칩 구현 완료 |
| 12-19 | 이브(EVE) P3 UX 개선: 대화 내역 세션 영속화(sessionStorage), 메시지 타임스탬프, 맞춤 플레이스홀더 및 에러 재시도 버튼 구현 | `frontend/common/components/eve_widget.html` | • **대화 내역 세션 영속화**: `sessionStorage` 기반(`EVE_HISTORY_KEY`)으로 대화 내역을 자동 저장·복원하여 탭 전환/새로고침 시에도 이전 대화가 보존되도록 구현. 퀵메뉴 내 [대화 초기화] 클릭 시 세션 스토리지를 비우고 깨끗한 웰컴 상태(`boot(true)`)로 리셋.<br>• **메시지 타임스탬프**: 모든 사용자 및 이브 말풍선 하단에 은은한 10px 잉크 컬러의 타임스탬프(`오전/오후 h:mm`, `.msg__meta`)를 렌더링하여 메시지 시점 파악 용이성 향상.<br>• **화면별 맞춤 플레이스홀더**: 현재 머무는 화면에 따라 입력창 힌트 문구 동적 전환 (내 화장대: `내 화장대 성분/루틴에 대해 물어보세요` / 제품 상세: `이 제품 성분이나 화장대 궁합을 물어보세요` / 분석: `선택 제품 비교/성분 주의점을 물어보세요` / 기본: `성분, 루틴, 화장대 무엇이든 물어보세요`).<br>• **실패 시 재시도 버튼**: 네트워크 오류·타임아웃 등 에러 응답 수신 시 말풍선 내에 `[🔄 다시 질문하기]` 버튼(`.eve-retry-btn`)을 자동 노출하고, 클릭 시 직전 질문으로 원클릭 재질의 전송.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 P3 세션 영속화·타임스탬프·플레이스홀더·재시도 버튼 구현 완료 |
| 12-19 | 이브(EVE) 메시지 시간/발신자 표시 스펙 정제: 개별 발신자명 생략, 인터랙티브 타임스탬프(hover/tap 노출, 10px #97928D), 30분/일자 변경 타임 디바이더 칩 구현 | `frontend/common/components/eve_widget.html` | • **발신자 표시 단순화**: 개별 말풍선 발신자명("이브")을 미표시하고 상단 헤더 구슬과 좌/우 정렬 및 색상으로 직관적 구분.<br>• **인터랙티브 타임스탬프**: 타임스탬프 기본 숨김 처리(`opacity: 0`, `max-height: 0`), PC hover 시 또는 모바일 말풍선 탭(`.is-time-open`) 시 부드럽게 10px `#97928D`로 전환 노출.<br>• **타임 디바이더 칩**: 이전 메시지와 30분 이상 간격이 발생하거나 일자가 변경된 경우 중앙에 미니멀한 타임 구분 칩(`.time-divider-chip`, "오후 9:45" 등) 1회 자동 삽입.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 메시지 시간/발신자 표시 스펙 정제 완료 |
| 12-19 | 이브(EVE) 메신저 인터랙션 4종 구현: 읽음 표시, 타이핑 인디케이터, 롱프레스 미니 팝오버(답장/복사) 및 가로 스와이프 답장 연동 | `frontend/common/components/eve_widget.html`<br>`backend/features/chatbot/schemas.py`<br>`backend/features/chatbot/service.py`<br>`backend/features/chatbot/routes.py` | • **1. '읽음' 표시**: 사용자 메시지 전송 시 좌측 하단 메타 영역에 10px `#97928D` '읽음' 배지(`.msg__read`) 150ms 페이드인 노출.<br>• **2. 타이핑 인디케이터**: 답변 준비 중 좌측 말풍선 내 퍼플(#A98BFF) 점 3개 순차 바운스(1.2s 루프) 애니메이션(`.bubble--typing`) 렌더링 및 헤더 구슬 퍼플 전환, 답변 완료 시 정식 말풍선 교체.<br>• **3. 롱프레스 팝오버**: 450ms 롱프레스(우클릭 지원) 시 `[답장]` / `[복사]` 미니 액션 팝오버(`.eve-msg-popover`) 노출. 복사 시 클립보드 복사 + 1.6s 토스트(`.eve-toast`), 답장 시 인용 바 오픈.<br>• **4. 가로 스와이프 답장**: 터치/포인터 가로 슬라이드(최대 60px 저항, 44px 이상 당기면 ↩ 원형 아이콘 노출) 후 손을 떼면 인용 바(`.eve-reply-bar`) 활성화. 백엔드 `ChatRequest`에 `reply_to` 컨텍스트 전달 및 Gemini 맥락 주입 연동 완료.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 챗봇 메신저 인터랙션 4종 및 백엔드 맥락 주입 연동 완료 |
| 12-19 | 이브(EVE) 화면 컨텍스트 칩 상세 스펙 반영 및 상품명 파싱 셀렉터 정밀화 | `frontend/common/components/eve_widget.html` | • **화면별 컨텍스트 칩 & 도트 컬러**: 내 화장대(`● 내 화장대 · 보유 N개 기준`, #FFB9CE 핑크), 제품 상세(`● 제품 상세 · {clean_name}`, #6FAEFF 블루), 분석/비교(`● 분석 · 선택 제품 N개 비교 중`, #A98BFF 퍼플), 탐색/홈(`● 홈/탐색 · 전체 1,689개 DB 기준`, #FFB9CE 핑크) 스펙 동기화.<br>• **스타일 & 규격**: `height: 26px`, `padding: 0 10px 0 8px`, `border-radius: 999px`, 배경 `#FFFFFF`, 테두리 `1px solid rgba(31,33,32,0.08)`, 텍스트 `11px 700 #57534F`, 6×6px 컬러 점, `max-width: 240px` 말줄임(ellipsis).<br>• **동적 연동**: 탭/화면 이동 시 대화 내역은 100% 보존하면서 위젯 오픈 시 칩 문구·점 색상·추천 질문(Q1~Q3)만 현재 화면 기준으로 실시간 갱신.<br>• **제품 상세명 셀렉터 정밀화**: `.product-detail-name` 및 공백 정규화 적용.<br>• 전체 회귀 테스트 381개 100% 통과. | `.\.venv\Scripts\pytest` (381 통과) | 작업 완료 | **공통**: 이브 화면 컨텍스트 칩 상세 스펙 반영 완료 |
| 12-19 | 이브(EVE) 상단 헤더 구슬·알약 배지 상태 통합 및 본문 임시 상태카드 제거 | `frontend/common/components/eve_widget.html`<br>`backend/features/chatbot/service.py` | • **본문 상태 카드 제거**: 말풍선 위에 반복되던 임시 미니 구슬 상태 카드("성분 조회 중" / "확인 완료 ✓")를 완전히 제거하고 본문은 깔끔한 말풍선만 노출.<br>• **상단 헤더 배지 상태 통합**: 상단 헤더 중앙 구슬 및 알약 배지 한 곳으로 상태 표시 단일화.<br>  - `idle`(대기): 핑크 구슬 + 알약 배지 "이브" (`bg: #1F2120`, `color: #FFFFFF`)<br>  - `loading`(분석 중): 퍼플 구슬 + 알약 배지 "분석 중…" (`bg: #5B45A8`, 좌측 10px 미니 스피너)<br>  - `done`(완료): 블루 구슬 + 알약 배지 "확인 완료" (`bg: #2C5E9E`, 좌측 10px 미니 체크) → 1.5초 후 대기("이브")로 부드럽게 복귀<br>• **배지 트랜지션**: 배지 너비/색상 변화에 `transition: width/background-color/border-color 200ms ease`, `white-space: nowrap` 적용.<br>• **타이핑 인디케이터**: 로딩 중 본문 하단에 점 3개(6×6px, #A98BFF) 타이핑 인디케이터 말풍선만 깔끔하게 노출 후 답변 도착 시 교체.<br>• 전체 회귀 테스트 440개 100% 통과 (440 passed, 1 skipped). | `.\.venv\Scripts\pytest` (440 통과) | 작업 완료 | **공통**: 이브 상단 구슬·배지 상태 통합 및 본문 상태 카드 제거 완료 |
| 12-20 | 이브(EVE) 패널 배경 불투명화, 상·하단 블러 페이드 커튼 경계선 제거, 퍼플 오르브 1.2초 보장, 하단 고정 안내문구 및 모바일 키보드 유지 개선 | `frontend/common/components/eve_widget.html`<br>`backend/features/chatbot/service.py` | • **배경 불투명 & 페이드 커튼**: 상단 `.eve-top-fade`(0~54%) 및 하단 `.eve-bottom-fade`(0~52%)를 불투명 `var(--eve-bg)`(`#F8F6F9`)로 채워 스크롤 시 헤더 뒤 검은 액션 버튼(`비교 화면으로 이동` 등) 비침을 100% 차단하고, 동일 색상 그라데이션 + `blur(14px)`로 단차나 선 없이 부드럽게 스며들도록 처리.<br>• **퍼플 오르브 1.2초 보장**: Mock/단순 안내 응답 시에도 `minPurpleMs = 1200`을 적용하여 '분석 중...' 오르브가 최소 1.2초 동안 안정적으로 유지된 후 완료로 전환되도록 타이머 보정.<br>• **하단 고정 안내문구 & 면책문구 정리**: 입력창(`.eve-input-bar`) 바로 아래 `<p class="eve-disclaimer">` 고정 안내문구를 추가하고, 말풍선마다 관성적으로 붙던 기계적 AI 면책 문구를 정리하여 하단 고정문구로 일원화(임신·질환 등 민감 질문 본문 1회 안전 안내는 유지).<br>• **모바일 키보드 유지**: 전송 버튼 `pointerdown`/`mousedown` 시 `e.preventDefault()`를 적용해 포커스 해제를 방지하고, 전송 중 `textarea` `disabled` 처리를 제거하여 `busy` 플래그로만 전송을 제어함으로써 모바일 가상 키보드가 내려가지 않도록 개선.<br>• 전체 회귀 테스트 511개 100% 통과 (511 passed, 1 skipped). | `.\.venv\Scripts\pytest` (511 통과) | PR 생성 대기 | **공통**: 이브 챗봇 상하단 페이드 커튼·퍼플 타이밍·고정 안내문구·모바일 키보드 유지 개선 완료 |
| 12-20 | 전체 페이지 공통 간격 토큰(6종) 통일, 헤더·검색창 표준 규격화 및 UI/UX 규칙 영구 문서화, 탭바 숨김 시 이브 구슬 완전 퇴장 처리 | `docs/team/H_프론트엔드.md`<br>`frontend/docs/UI간격_단일고정토큰통일및디자인시스템규칙반영_v1.0.md`<br>`frontend/assets/css/app.css`<br>`frontend/common/components/eve_widget.html` | • **공통 간격 토큰 통일**: 홈·탐색·검색·화장대·분석·마이 아카이브에 `:root` 6대 단일 고정 토큰(`--page-px: 16px`, `--header-h: 56px`, `--space-section: 24px`, `--space-block: 12px`, `--space-tight: 4px`, `--space-card: 16px`, `--gap-card: 12px`) 정의 및 일괄 적용.<br>• **헤더 및 검색창 일치화**: 홈 헤더 우측 상단 🔍 검색 버튼 신설, 탐색 헤더 중복 돋보기 제거, 탐색 ↔ 검색창 스타일(44px, border-radius 999px) 100% 일치화.<br>• **검색 뒤로가기 버그 수정**: `history.back()` 및 앱 내부 복귀 fallback 로직 적용.<br>• **UI/UX 규칙 영구 문서화**: `CLAUDE.md`, `docs/01_공통규칙.md`, `docs/planning/02_screen-design.md`에 단일 고정값 원칙 반영.<br>• **이브 위젯 연동**: 스크롤 시 탭바 숨김과 연동하여 이브 플로팅 구슬 및 툴팁이 화면 아래로 완전 퇴장(`translateY(calc(100% + 80px))` + `opacity: 0`)하도록 개선.<br>• 전체 회귀 테스트 518개 100% 통과 (517 passed, 1 skipped). | `.\.venv\Scripts\pytest` (517 통과) | 커밋 완료 | **공통**: 전체 페이지 공통 간격 토큰 통일 및 UI/UX 디자인 시스템 규칙 영구 명문화 완료 |
