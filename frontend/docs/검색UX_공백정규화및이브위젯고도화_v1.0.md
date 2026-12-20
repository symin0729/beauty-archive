# 검색 UX 공백 정규화 및 이브 챗봇 위젯 모션 고도화

- **작업 목적**: 검색어 띄어쓰기/붙여쓰기(무공백/다중 공백) 정규화 검색 지원, 검색창 인터랙션(좌측 돋보기 고정 및 우측 X 버튼 분리) 개선, 이브 챗봇 위젯 모션 및 스크롤 최하단 버튼 가림 방지 최적화, 개인정보 처리방침 AI 국외 이전 조항 명문화
- **분석 및 작성 일자**: 2026-12-21
- **작성자**: H (프론트엔드 · PM)
- **코드 변경 여부**: 코드 수정 수반 (프론트엔드 템플릿, CSS, 백엔드 리포지토리, 테스트 코드)

---

## 1. 확정 사항

1. **검색어 공백 정규화 검색**:
   - 브랜드명과 제품명이 붙어 있거나(`아누아어성초`), 제품명 내부 공백이 생략된 형태(`어성초77토너`), 불필요한 다중 공백이 포함된 경우에도 정규화(`REPLACE(..., ' ', '')`) 매칭을 통해 정확한 제품을 검색하고 최우선 노출하도록 개선.
2. **검색창 UI 및 인터랙션 통일**:
   - 좌측 돋보기(🔍) 아이콘은 검색 실행 버튼으로 상시 고정.
   - 검색어가 입력되었을 때만 우측 슬롯에 삭제(×) 버튼 노출.
   - 검색창 Placeholder를 `제품·브랜드 또는 성분 검색`으로 홈/탐색/검색 전체 화면 100% 일치화.
   - 올리브영 스타일 1줄 Sticky 필터·정렬 칩 바의 상단 고정(`top: 0`, `z-index: 100`, `backdrop-filter: blur(12px)`) 및 여백 토큰 표준화.
3. **이브 챗봇 위젯 및 모션 최적화**:
   - 스크롤 시 선제 안내 툴팁 자동 페이드아웃 및 닫기 처리.
   - 페이지 최하단(바닥 80px 이내) 스크롤 시 이브 플로팅 구슬 자동 퇴장(`is-near-bottom`)을 통해 하단 액션 버튼/CTA 가림 현상 원천 차단.
4. **개인정보 처리방침 AI 국외 이전 조항 추가**:
   - `frontend/features/profile/privacy.html`에 ⑥ 생성형 AI 서비스(이브) 이용 및 국외 이전(OpenAI, Google) 항목 추가 (목적 외 비학습 및 즉시 파기 원칙 명시).

---

## 2. 현재 구현

- `backend/features/products/repository.py`:
  - `search` 및 `search_with_ingredients` 함수에 무공백 파라미터(`full_q_ns`, `nsw{i}`) 및 `REPLACE(LOWER(...), ' ', '')` 검색 조건/정렬 가중치 추가.
- `frontend/features/products/search.html`:
  - 검색창 좌측 제출 돋보기 버튼 및 우측 클리어 버튼 분리.
  - 검색 결과 화면에서 Sticky 필터 칩 바의 상단 배치 및 모드 전환 인터랙션 안정화.
- `frontend/features/home/home.html`, `frontend/features/products/explore.html`:
  - 검색 필드 플레이스홀더 텍스트 및 검색창 구조 통일.
- `frontend/assets/css/app.css`, `frontend/assets/css/responsive.css`, `frontend/base.html`:
  - Sticky 필터 바 CSS 정돈 및 스크롤 감지 기반 바닥 이브 구슬 숨김(`is-near-bottom`) 클래스 연동.
- `frontend/common/components/eve_widget.html`:
  - 이브 모션 에셋, 동의 팝업 플로우, 챗봇 대화 UI 고도화.
- `tests/features/products/test_search_ux.py`:
  - 붙여쓰기/다중 공백 정규화 검색에 대한 단위/통합 테스트(`test_search_whitespace_normalization`) 추가 및 검증 완료.

---

## 3. 문제점 (개선 전)

- 모바일 키보드로 타이핑 시 띄어쓰기를 생략하는 사용자 습관(예: `아누아토너`, `어성초77수딩토너`)에 대해 기존 LIKE 검색이 0건으로 처리되는 UX 저하 발생.
- 검색 입력창에서 돋보기 아이콘과 X 아이콘이 같은 트레일링 슬롯을 공유하여 글자 입력 시 검색 버튼이 사라져 폼 제출 인터랙션이 모호했던 문제.
- 모바일 화면에서 페이지 최하단으로 스크롤했을 때 이브 플로팅 구슬이 하단 고정 버튼이나 체크박스를 일부 가릴 수 있었던 문제.

---

## 4. 제안 사항 및 향후 과제

- **동의어/오타 교정 사전 연계**: 향후 검색 로그를 기반으로 자주 입력되는 오타나 줄임말(예: `독도토너`, `시카플라스트`)에 대한 유의어 사전 매핑 검토.
- **실제 모바일 기기 검수**: 다양한 뷰포트(iOS 사파리 주소창 높이 변화, 안드로이드 소프트 키보드 등)에서의 실기기 테스트 지속 수행.

---

## 5. 수정 대상 및 변경 내용 상세

| 파일 경로 | 수정 내용 |
|---|---|
| `backend/features/products/repository.py` | 띄어쓰기 무시 검색 로직(`REPLACE(..., ' ', '')`) 및 루틴 스텝별 정렬 가중치 반영 |
| `frontend/features/products/search.html` | 돋보기 버튼 좌측 고정, 우측 X 버튼 분리, 플레이스홀더 통일 |
| `frontend/features/home/home.html` | 홈 인라인 검색창 플레이스홀더 통일 |
| `frontend/features/products/explore.html` | 탐색 검색창 플레이스홀더 통일 |
| `frontend/features/profile/privacy.html` | ⑥ 생성형 AI 서비스(이브) 이용 및 국외 이전 조항 명시 |
| `frontend/common/components/eve_widget.html` | 이브 챗봇 UI, 모션 에셋 및 동의 플로우 고도화 |
| `frontend/assets/css/app.css` | Sticky 필터 바 상단 고정 스타일, 하단 여백 및 이브 플로팅 클래스 반영 |
| `frontend/base.html` | 스크롤 최하단 감지 기반 이브 플로팅 구슬 자동 숨김(`is-near-bottom`) 및 캐시버스팅 갱신 |
| `tests/features/products/test_search_ux.py` | 공백 정규화 검색 테스트 케이스 추가 및 placeholder 단언문 동기화 |

---

## 6. 테스트 결과 및 미검증 사항

- **테스트 결과**: 전체 회귀 테스트 **530개 통과 (1개 스킵)** (`pytest` 성공)
- **미검증 사항**: 
  - 특정 외산 안드로이드 저가형 기기의 특이 해상도에서의 가로 스크롤 성능 (추후 실기기 QA 필요)
