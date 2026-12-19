# [조사 보고서 02] End-to-End 개발 과정 분석

> **문서 번호**: REPORT-02  
> **프로젝트명**: Beauty Archive (뷰티 아카이브)  
> **팀명**: ROUTINERS  
> **작성 일자**: 2026-12-19  
> **참고 기준**: 팀 작업 방식(`00_팀작업방식.md`), 팀원별 업무 문서(`H_프론트엔드.md`, `J_데이터.md`, `M_백엔드.md`), Git 커밋 이력, 배포 가이드

---

## 1. 조사 목적

본 조사는 아이디어 구상 및 문제 정의부터 데이터 엔지니어링, 풀스택 아키텍처 구현, 클라우드 배포, 그리고 사용자 테스트(UT) 기반 피벗에 이르는 **Beauty Archive의 전체 개발 생애주기(End-to-End Lifecycle)를 객관적으로 복원하고, 팀 협업 및 AI 도구와의 결합 프로세스를 명문화**하는 것을 목적으로 한다.

---

## 2. 조사 기준 및 참고 자료

1. **팀 협업 및 프로세스 규정**:
   - `docs/00_팀작업방식.md` (단일 소유권 원칙, 비동기 요청함 시스템)
   - `CLAUDE.md` (AI 작업 규칙 및 해요체 스타일 가이드)
2. **역할별 작업 일지 및 이력**:
   - `docs/team/H_프론트엔드.md` (기획 총괄 & 프론트엔드 - 이준형)
   - `docs/team/J_데이터.md` (데이터 엔지니어링 & 기획 - 이지현)
   - `docs/team/M_백엔드.md` (백엔드 & PR 머지/문서 관리 - 민서영)
3. **코드 및 배포 이력**:
   - GitHub 커밋 로그 (107개 이상의 PR 및 머지 커밋)
   - `docs/04_vercel-supabase-guide.md` (클라우드 배포 및 마이그레이션 이력)

---

## 3. 핵심 조사 결과 요약

```mermaid
flowchart TD
    S1["1. 문제 정의 & 기획<br>(Gemini 심층 법령 리서치)"] --> S2["2. 데이터 구축 & 검수<br>(1,600개 DB / check_seed.py)"]
    S2 --> S3["3. 풀스택 아키텍처 구현<br>(FastAPI + Jinja2 + Antigravity)"]
    S3 --> S4["4. 클라우드 배포 & 마이그레이션<br>(Vercel + Supabase Seoul)"]
    S4 --> S5["5. 성능 최적화 스프린트<br>(로딩 15s -> 1.5s 10배 단축)"]
    S5 --> S6["6. UT & 프로덕트 고도화<br>(1·2차 사용성 테스트 / 피벗)"]
```

- **체계적 11단계 개발 라이프사이클 완수**: 기획 $\rightarrow$ 조사 $\rightarrow$ PRD/설계 $\rightarrow$ 데이터 구축 $\rightarrow$ 백엔드 $\rightarrow$ 룰 엔진 $\rightarrow$ 프론트엔드 $\rightarrow$ 연동 $\rightarrow$ 테스트 $\rightarrow$ 배포 $\rightarrow$ UT 개선 전 과정을 단 10일 만에 완결.
- **철저한 단일 책임 분담 (R&R)**: 기획/UI 원본(이준형), 데이터 계약 원본(이지현), API/규칙 원본(민서영)의 문서 소유권을 분리하여 충돌 방지.
- **인간-AI 협업 시너지**: Gemini의 리서치/설계 역량과 Antigravity의 에이전틱 코드 생성 및 324개 테스트 자동화를 유기적으로 결합.

---

## 4. 11단계 개발 프로세스 상세 분석

```mermaid
sequenceDiagram
    autonumber
    participant H as H (이준형 - PM/프론트)
    participant J as J (이지현 - 데이터)
    participant M as M (민서영 - 백엔드)

    Note over H,M: 1~3단계: 기획 & 설계
    H->>M: H-1~H-3: 화면설계서 및 온보딩 플로우 공유
    Note over H,M: 4~6단계: 데이터 & 백엔드 룰 엔진
    J->>M: J-1~J-6: 1,600개 제품, 25종 알레르기, 4종 오일류 시드 전달
    M->>M: check_seed.py 자동 검증 및 분석 엔진(service.py) 구축
    Note over H,M: 7~8단계: 프론트엔드 & 풀스택 연동
    M->>H: M-4/M-16: API 명세서 v3.5 및 프리뷰(/dev/preview) 제공
    H->>H: 5개 탭, 반응형 2열 그리드, 비교표 템플릿 제작
    Note over H,M: 9~10단계: 배포 & 성능 최적화
    J->>M: Supabase 서울 리전 DB 정보 공유
    M->>M: Vercel 배포, 쿼리 배치화 & 리전 정렬 (15s->1.5s 단축)
    Note over H,M: 11단계: UT & 이터레이션
    J->>H: 1차 UT 피드백 (가격 쉼표 누락, 복잡한 문구)
    H->>M: 캘린더 제거, 팩트 카피 전환, 코드 프리즈(12/21)
```

### 단계 1: 문제 정의 및 서비스 기획
- **주요 내용**: 화장품 과잉 소비 및 고기능성 성분 중복 사용에 따른 피부 장벽 손상 문제 해결 목표 수립.
- **도구 및 역할**: Gemini Enterprise (화장품법 리서치), 이준형 (PM 총괄).
- **산출물**: [01_mvp-scope.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/01_mvp-scope.md), 기획 브리프.

### 단계 2: 경쟁사 및 사용자 조사
- **주요 내용**: '화해', '올리브영' 등의 랭킹·리뷰 중심 UX 분석 $\rightarrow$ 주관적 평점의 신뢰도 한계를 극복하는 **‘공공데이터 기반 팩트 체크’** 차별화 전략 수립.
- **도구 및 역할**: Gemini (경쟁사 기능 매트릭스 분석), 팀 공통.

### 단계 3: PRD 및 UX/UI 설계
- **주요 내용**: 5개 탭 구조, 5단계 루틴 슬롯, 3대 기능성 중복 감지 규칙, 해요체 라이팅 정책 수립.
- **도구 및 역할**: Figma, Gemini (SVG 레이아웃 도출), 이준형 ([02_screen-design.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/02_screen-design.md) v1.0~v5.5).

### 단계 4: 제품·성분 데이터 수집 및 전처리
- **주요 내용**: 1,600개 제품, 2,751개 성분, 59,598개 관계 매핑, 25개 알레르기 유발 성분, 382개 오일 계열 성분 정제.
- **도구 및 역할**: Excel, Python Regex (순수 상품명 추출), 이지현 ([03_data-contract.md](file:///c:/Users/user/Desktop/beauty-archive/docs/03_data-contract.md)).

### 단계 5: 데이터베이스 및 백엔드 설계
- **주요 내용**: SQLite 및 PostgreSQL 듀얼 스키마 설계, 외래 키 무결성 보장, 인덱싱 최적화.
- **도구 및 역할**: Antigravity, 민서영 (`schema.sql`, `postgres_db.py`, `check_seed.py`).

### 단계 6: 성분 분석 로직 및 룰 엔진 구현
- **주요 내용**: 3대 기능성 중복 교집합 연산, 루틴 내 제품 교체 시 성분 변화 diff 알고리즘 구현.
- **도구 및 역할**: Python Set-algebra, 민서영 (`analysis/service.py`, `analysis/repository.py`).

### 단계 7: 프론트엔드 및 사용자 인터페이스 구현
- **주요 내용**: Jinja2 템플릿 기반 모바일 반응형 UI (48px 터치 영역, 가로 넘침 방지 스크롤).
- **도구 및 역할**: Antigravity, 이준형 (`frontend/features/*`, `app.css`).

### 단계 8: 프론트엔드·백엔드 연동
- **주요 내용**: `/dev/preview` 모의 데이터 환경을 활용한 병렬 개발 후 실제 API 명세서 v3.5 기반 연동.
- **도구 및 역할**: 이준형 & 민서영 (요청함 H-6, M-16을 통한 비동기 규격 동기화).

### 단계 9: 테스트 및 디버깅
- **주요 내용**: N+1 쿼리 최적화, Jinja2 변수 스코프 수정, 324개 자동화 테스트 작성 및 전원 통과.
- **도구 및 역할**: Pytest, Antigravity (`tests/`, `test_performance.py`).

### 단계 10: GitHub 협업 및 클라우드 배포
- **주요 내용**: `feature/work_*` 브랜치 격리, Vercel Serverless + Supabase PostgreSQL (서울 리전) 배포.
- **도구 및 역할**: Vercel, Supabase, 민서영 & 이지현 ([04_vercel-supabase-guide.md](file:///c:/Users/user/Desktop/beauty-archive/docs/04_vercel-supabase-guide.md)).

### 단계 11: 사용자 테스트(UT) 및 개선
- **주요 내용**: 20대 타깃 1·2차 UT 진행 $\rightarrow$ 홈 캘린더 더미 제거, 팩트 카피 전환, 가격 천 단위 쉼표 적용.
- **도구 및 역할**: 이지현 (1차 UT), 이준형 (2차 UT & UI 감사), [09_final-sprint-and-presentation-plan.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/09_final-sprint-and-presentation-plan.md).

---

## 5. 단계별 주요 산출물 및 도구 매핑

| 개발 단계 | 주요 산출물 | 핵심 기술 및 AI 도구 | 담당자 |
|---|---|---|---|
| **기획 & PRD** | PRD v5.6, MVP 고정 범위, 공통규칙 | Google Gemini Enterprise | 이준형 (PM) |
| **UX/UI 디자인** | 화면설계서 v5.5, 브랜드 SVG 5종, 피그마 시안 | Figma, Gemini (SVG) | 이준형 |
| **데이터 엔지니어링** | 1,600개 Seed CSV, 데이터 계약서 v0.13 | Python, Excel, Gemini Regex | 이지현 |
| **백엔드 & 엔진** | FastAPI 6대 라우터, 성분 분석 룰 엔진 | Python 3.12, Antigravity | 민서영 |
| **프론트엔드 UI** | 18개 Jinja2 템플릿, CSS 디자인 시스템 | HTML5/CSS3, Antigravity | 이준형 |
| **클라우드 배포** | Supabase DB (서울), Vercel 웹앱 | Vercel, Supabase, Psycopg3 | 민서영, 이지현 |
| **품질 & 테스트** | 324개 단위/통합 테스트, check_seed 도구 | Pytest, SQLAlchemy Listener | 민서영 |
| **UT & 고도화** | 1·2차 UT 결과보고서, 스프린트 대시보드 | UI 감사 보고서, Sprint Dashboard | 팀 공통 |

---

## 6. 확인된 사실과 미확정 사항

### 확인된 사실 (Verified Facts)
- 11단계 개발 전 과정이 Git 커밋(PR #1 ~ #107) 및 작업 일지(`docs/team/`)로 100% 추적 가능함.
- 브랜치 충돌 및 데이터 유실 0건 달성 (단일 소유권 및 PR 머지 규칙 준수).
- 324개 테스트가 실제 로컬 및 CI 환경에서 통과함.

### 미확정 및 제한 사항 (Limitations)
- 3차 UT(외부 대규모 수강생 대상)는 발표 당일 현장 데모 부스 운영으로 이관됨.
- EVE 챗봇의 런타임 LLM API는 발표 시연 안정성을 위해 모의(Mock) 위젯 모드로 탑재됨.

---

## 7. 발표자료 활용 포인트

```
[발표 시연 및 스토리라인 구성]
1. 문제 인식: "화장품은 많은데 왜 내 피부는 여전히 뒤집힐까?" (성분 중복 문제)
2. 솔루션 도출: "공공데이터 기반 팩트 체크 & 5단계 루틴 시뮬레이션"
3. 협업 프로세스: "단일 소유권 & 비동기 요청함 기반 무충돌 애자일 개발"
4. 엔지니어링 극복: "클라우드 마이그레이션 및 쿼리 최적화로 15초 -> 1.5초 달성"
5. 고객 검증: "1·2차 UT를 통한 빠른 피벗과 서비스 군더더기 제거"
```

---

## 8. 최종 요약

Beauty Archive의 End-to-End 개발 과정은 단순한 기능 코딩을 넘어, **‘기획 $\rightarrow$ 데이터 표준화 $\rightarrow$ 룰 엔진 구현 $\rightarrow$ 클라우드 배포 $\rightarrow$ 성능 최적화 $\rightarrow$ 실사용자 검증’**의 프로덕트 풀 사이클을 빈틈없이 완수한 성공적인 엔지니어링 사례이다. 팀원 간의 유기적 역할 분담과 AI 도구의 정밀한 통제가 결합되어 최고 수준의 개발 생산성을 입증하였다.
