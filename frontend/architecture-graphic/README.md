# Beauty Archive 발표자료 7페이지: 성분 분석 및 기술 아키텍처

Beauty Archive 발표자료 **7페이지(결정론적 룰 엔진 및 성분 분석 구조)**에 삽입할 독립형 16:9 1920×1080 기술 다이어그램입니다.

---

## 📁 파일 구성
* [`index.html`](index.html): 실시간 인터랙션 및 입자 흐름이 동작하는 1920×1080 아키텍처 다이어그램 (정적 모드 지원)
* [`style.css`](style.css): 파스텔 핑크·블루 테마, 글래스모피즘 3단 구조 및 기술 스택 스타일
* [`script.js`](script.js): SVG 파티클 플로우, 엔진 단계별 순차 하이라이트 애니메이션 및 캡처 모드 컨트롤러

---

## 🏛️ 다이어그램 3단 구성

1. **LEFT: ANALYSIS INPUT (입력 계층)**
   * **Input 01**: 제품 및 성분 데이터 (`Product ID`, `Ingredient ID`, 전성분 원문, 정규화 매핑 59,598건)
   * **Input 02**: 기능 및 근거 데이터 (식약처 트랙 A 5종, 연구 논문 트랙 B 5종, 검증 상태, 주/보조 근거)
2. **CENTER: DETERMINISTIC RULE ENGINE (결정론적 룰 엔진 계층)**
   * **01**: 표준 성분 ID 매칭 (KCIA 이명/별칭 정규화)
   * **02**: 공통 성분 교집합 계산 (`counts[iid] >= 2`)
   * **03**: 검증된 기능 태그 및 주근거 조회 (식약처 심사 완료 & 고시 주성분 필터)
   * **04**: 기능 분류 교집합 및 데이터 상태 판정 (4대 상태 코드 도출)
3. **RIGHT: ANALYSIS OUTPUT (결과 계층)**
   * **4대 판정 상태**: `overlap_found` (중복 확인), `no_overlap` (중복 없음), `partial` (부분 분석), `pending` (판정 보류)
   * **제공 정보 패키지**: 공통 성분, 공통 기능 분류, 근거 출처 (보고번호/DOI), 데이터 누락 및 확인 범위
4. **FOOTER: 기능 경로 구분 & 기술 스택**
   * **루틴 분석 vs 제품 간 비교** 기능 차이 명시
   * **Tech Stack**: Frontend (Jinja2, Vanilla JS) · Backend (FastAPI, Python) · Database (SQLite)

---

## 📸 Canva / PPT 삽입용 스크린샷 캡처 방법

1. 브라우저에서 [`index.html`](index.html)을 엽니다.
2. 우측 상단의 **[애니메이션 정지 (정적 캡처 모드)]** 버튼을 누르거나, 키보드 **`Space` 키**를 누릅니다.
3. **`H` 키**를 눌러 컨트롤 바를 숨깁니다.
4. **`F11` (전체화면)**을 누른 뒤 **`Win + Shift + S`**로 깨끗하게 캡처하여 Canva 슬라이드에 삽입합니다.
