# [조사 보고서 02] End-to-End 개발 과정 분석

> **문서 번호**: REPORT-02  
> **프로젝트명**: Beauty Archive (뷰티 아카이브)  
> **팀명**: ROUTINERS  
> **작성 일자**: 2026-12-19  
> **참고 기준**: 팀 작업 방식(`00_팀작업방식.md`), 충돌 이력(`충돌이력.md`), 팀원별 업무 문서(`H_프론트엔드.md`, `J_데이터.md`, `M_백엔드.md`), Git 커밋 이력, 배포 가이드

---

## 1. 조사 목적

본 조사는 아이디어 구상 및 문제 정의부터 데이터 엔지니어링, 풀스택 아키텍처 구현, 클라우드 배포, 그리고 사용자 테스트(UT) 기반 피벗에 이르는 **Beauty Archive의 전체 개발 생애주기(End-to-End Lifecycle)를 객관적으로 복원하고, 팀 협업 및 AI 도구와의 결합 프로세스를 명문화**하는 것을 목적으로 한다.

---

## 2. 조사 기준 및 참고 자료

1. **팀 협업 및 프로세스 규정**:
   - `docs/00_팀작업방식.md` (단일 소유권 원칙, 비동기 요청함 시스템)
   - `충돌이력.md` (중앙 집중식 머지 충돌 관리 및 해결 기록)
   - `CLAUDE.md` (AI 작업 규칙 및 해요체 스타일 가이드)
2. **역할별 작업 일지 및 이력**:
   - `docs/team/H_프론트엔드.md` (기획 총괄 & 프론트엔드 - 이준형)
   - `docs/team/J_데이터.md` (데이터 엔지니어링 & 기획 - 이지현)
   - `docs/team/M_백엔드.md` (백엔드 & PR 머지/문서 관리 - 민서영)
3. **코드 및 배포 이력**:
   - GitHub 커밋 및 PR 이력 (PR #1 ~ #100+ 및 기능별 브랜치 이력)
   - `docs/04_vercel-supabase-guide.md` (클라우드 배포 및 마이그레이션 이력)
   - `docs/reports/UI_UX_FEATURE_FEEDBACK_AND_RECOMMENDATION_REPORT.md` (1차 UT 및 감사 보고서)

---

## 3. 핵심 조사 결과 요약

```mermaid
flowchart TD
    S1["1. 문제 정의 & 기획<br>(Gemini 심층 법령 리서치 / PRD)"] --> S2["2. 데이터 구축 & 검수<br>(1,600개 DB / check_seed.py)"]
    S2 --> S3["3. 풀스택 아키텍처 구현<br>(FastAPI + Jinja2 + Antigravity)"]
    S3 --> S4["4. 클라우드 배포 & 연동<br>(Vercel + Supabase Seoul)"]
    S4 --> S5["5. 성능 최적화 스프린트<br>(지연시간 15s -> 1.5s 90% 단축)"]
    S5 --> S6["6. UT & 프로덕트 고도화<br>(20대 심층 UT / 온보딩 피벗)"]
```

- **병렬 애자일 개발 라이프사이클 완수**: 기획 $\rightarrow$ 조사 $\rightarrow$ PRD/설계 $\rightarrow$ 데이터 구축 $\rightarrow$ 백엔드 $\rightarrow$ 룰 엔진 $\rightarrow$ 프론트엔드 $\rightarrow$ 연동 $\rightarrow$ 테스트 $\rightarrow$ 배포 $\rightarrow$ UT 개선 전 과정을 약 10일간의 집중 스프린트(12/09~12/19)를 통해 병렬 협업으로 완결.
- **철저한 단일 책임 분담 (R&R)**: 기획/UI 원본(이준형), 데이터 계약 원본(이지현), API/규칙 및 머지 관리 원본(민서영)의 문서 소유권을 분리하여 체계적 협업 수행.
- **체계적 충돌 관리 및 데이터 무결성 보존**: 브랜치 병합 과정에서 발생한 충돌을 `충돌이력.md`에 전수 기록하고 중앙 집중식으로 해결하여 **코드 및 데이터 손실 0건** 달성.
- **인간-AI 협업 시너지**: Gemini의 리서치/설계 보조와 Antigravity의 에이전틱 코드 생성 및 340개 테스트 케이스 확장을 결합하고, 최종 품질과 의사결정은 엔지니어가 직접 검토·승인.

---

## 4. 개발 프로세스 상세 분석

```mermaid
sequenceDiagram
    autonumber
    participant H as H (이준형 - PM/프론트)
    participant J as J (이지현 - 데이터)
    participant M as M (민서영 - 백엔드/머지)

    Note over H,M: 기획 & 설계 (병렬 착수)
    H->>M: H-1~H-3: 화면설계서 및 온보딩 플로우 공유
    Note over H,M: 데이터 정제 & 백엔드 룰 엔진 구현
    J->>M: J-1~J-6: 1,600개 제품, 25종 알레르기, 4종 오일류 시드 전달
    M->>M: check_seed.py 자동 검증 및 분석 엔진(service.py) 구축
    Note over H,M: 프론트엔드 UI & 풀스택 연동
    M->>H: M-4/M-16: API 명세서 v3.5 및 프리뷰(/dev/preview) 제공
    H->>H: 5개 탭, 반응형 2열 그리드, 비교표 템플릿 제작
    Note over H,M: 클라우드 배포 & 성능 최적화
    J->>M: Supabase 서울 리전 DB 정보 공유
    M->>M: Vercel 배포, 쿼리 배치화 & 리전 정렬 (15s->1.5s 개선)
    Note over H,M: 사용자 테스트(UT) & 피벗
    J->>H: 1차 심층 UT 결과 공유 (복잡한 온보딩, 가격 쉼표 등)
    H->>M: 미연동 더미 UI 제거, In-place Upgrade 온보딩 개편
```

### 단계 1: 문제 정의 및 서비스 기획 (Phase 1)
- **주요 내용**: 화장품 과잉 소비 및 고기능성 성분 중복 사용에 따른 피부 장벽 손상 문제 해결 목표 수립.
- **도구 및 역할**: Gemini Enterprise (화장품법 및 규제 리서치), 이준형 (PM 총괄).
- **산출물**: [01_mvp-scope.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/01_mvp-scope.md), 기획 브리프.

### 단계 2: 경쟁사 및 사용자 조사 (Phase 2)
- **주요 내용**: '화해', '올리브영' 등의 랭킹·리뷰 중심 UX 분석 $\rightarrow$ 주관적 평점의 한계를 극복하는 **‘식약처 고시 및 공공데이터 기반 팩트 체크’** 차별화 전략 수립.
- **도구 및 역할**: Gemini (경쟁사 기능 매트릭스 분석 지원), 팀 공통.

### 단계 3: PRD 및 UX/UI 설계 (Phase 3)
- **주요 내용**: 5개 탭 구조, 5단계 루틴 슬롯, 3대 기능성 중복 감지 규칙, 해요체 라이팅 정책 수립.
- **도구 및 역할**: Figma, Gemini (SVG 레이아웃 프로토타이핑), 이준형 ([02_screen-design.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/02_screen-design.md) v1.0~v5.5).

### 단계 4: 제품·성분 데이터 수집 및 전처리 (Phase 4)
- **주요 내용**: 1,600개 제품, 2,751개 성분, 59,598개 관계 매핑, 25개 알레르기 유발 성분, 382개 오일 계열 성분 정제.
- **도구 및 역할**: Excel, Python Regex (순수 상품명 추출), 이지현 ([03_data-contract.md](file:///c:/Users/user/Desktop/beauty-archive/docs/03_data-contract.md)).

### 단계 5: 데이터베이스 및 백엔드 설계 (Phase 5)
- **주요 내용**: SQLite 및 PostgreSQL 듀얼 스키마 설계, 외래 키 무결성 보장, 인덱싱 최적화.
- **도구 및 역할**: Antigravity, 민서영 (`schema.sql`, `postgres_db.py`, `check_seed.py`).

### 단계 6: 성분 분석 로직 및 룰 엔진 구현 (Phase 6)
- **주요 내용**: 3대 기능성 중복 교집합 연산, 루틴 내 제품 교체 시 성분 변화 diff 알고리즘 구현.
- **도구 및 역할**: Python Set-algebra, 민서영 (`analysis/service.py`, `analysis/repository.py`).

### 단계 7: 프론트엔드 및 사용자 인터페이스 구현 (Phase 7)
- **주요 내용**: Jinja2 템플릿 기반 모바일 반응형 UI (48px 터치 영역 보장, 가로 넘침 방지 스크롤).
- **도구 및 역할**: Antigravity, 이준형 (`frontend/features/*`, `app.css`, `responsive.css`).

### 단계 8: 프론트엔드·백엔드 연동 (Phase 8)
- **주요 내용**: `/dev/preview` 모의 데이터 환경을 활용한 병렬 개발 후 실제 API 명세서 v3.5 기반 연동.
- **도구 및 역할**: 이준형 & 민서영 (요청함 H-6, M-16을 통한 비동기 규격 동기화).

### 단계 9: 테스트 및 디버깅 (Phase 9)
- **주요 내용**: N+1 쿼리 최적화, Jinja2 변수 스코프 수정, 340개 자동화 테스트 작성 및 검증.
- **도구 및 역할**: Pytest, Antigravity (`tests/`, `test_performance.py`).

### 단계 10: GitHub 협업 및 클라우드 배포 (Phase 10)
- **주요 내용**: `feature/work_*` 브랜치 분리, 머지 매니저의 충돌 이력 관리(`충돌이력.md`), Vercel Serverless + Supabase PostgreSQL (서울 리전) 배포.
- **도구 및 역할**: Vercel, Supabase, 민서영 & 이지현 ([04_vercel-supabase-guide.md](file:///c:/Users/user/Desktop/beauty-archive/docs/04_vercel-supabase-guide.md)).

### 단계 11: 사용자 테스트(UT) 및 개선 (Phase 11)
- **주요 내용**: 20~24세 여성 4명 대상 1차 심층 UT 진행 $\rightarrow$ 홈 캘린더 미연동 더미 UI 제거, 팩트 카피 전환, 가격 천 단위 쉼표 적용, In-place Upgrade 온보딩 구조 개편.
- **도구 및 역할**: 이지현 (1차 심층 UT 진행 및 문제 도출), 이준형 (UI/UX 감사 및 개편안 수립), 민서영 (데이터 및 API 반영).

---

## 5. 단계별 주요 산출물 및 도구 매핑

| 개발 단계 | 주요 산출물 | 핵심 기술 및 AI 도구 | 담당자 |
|---|---|---|---|
| **기획 & PRD** | PRD v5.6, MVP 고정 범위, 공통규칙 | Google Gemini Enterprise (리서치 보조) | 이준형 (PM) |
| **UX/UI 디자인** | 화면설계서 v5.5, 브랜드 SVG 5종, 피그마 시안 | Figma, Gemini (SVG 레이아웃 초안) | 이준형 |
| **데이터 엔지니어링** | 1,600개 Seed CSV, 데이터 계약서 v0.13 | Python, Excel, Gemini (정규표현식 초안) | 이지현 |
| **백엔드 & 엔진** | FastAPI 6대 라우터, 성분 분석 룰 엔진 | Python 3.12, Antigravity (코드 생성 보조) | 민서영 |
| **프론트엔드 UI** | 18개 Jinja2 템플릿, CSS 디자인 시스템 | HTML5/CSS3, Antigravity (반응형 템플릿 구현) | 이준형 |
| **클라우드 배포** | Supabase DB (서울), Vercel 웹앱 | Vercel, Supabase, Psycopg3 | 민서영, 이지현 |
| **품질 & 테스트** | 340개 단위/통합 테스트, check_seed 도구 | Pytest, SQLAlchemy Listener | 민서영 |
| **UT & 고도화** | 1차 UT 피드백 보고서, UI/UX 감사 보고서 | 심층 인터뷰, UI/UX Audit Report | 팀 공통 |

---

## 6. 확인된 사실과 미확정 사항

### 확인된 사실 (Verified Facts)
- Git 커밋 로그 및 작업 일지(`docs/team/`)를 통해 기획 $\rightarrow$ 데이터 $\rightarrow$ 백엔드 $\rightarrow$ 프론트엔드 $\rightarrow$ 배포에 이르는 전 과정이 투명하게 추적됨.
- `충돌이력.md`에 브랜치 병합 충돌 이력이 체계적으로 기록되어 있으며, 머지 매니저의 중재를 통해 코드 및 데이터 유실 없이 성공적으로 통합됨.
- 1차 심층 사용자 테스트(20~24세 4명)를 통해 도출된 사용성 페인포인트가 실제 코드 및 UI 개선으로 이어짐.
- 340개 테스트 중 339개가 통과함 (1개 PostgreSQL 통합 테스트는 로컬 환경 스킵).

### 미확정 및 제한 사항 (Limitations)
- 40대 사용자 등 다연령층 대상의 대규모 정량적 사용성 평가는 MVP 이후 과제로 분류됨.
- EVE 챗봇은 시연 안정성을 위해 모의(Mock) 위젯 모드로 탑재됨.

---

## 7. 발표자료 활용 포인트

```
[발표 전달 핵심 메시지]
1. 완결성: "10일간의 고밀도 스프린트로 기획부터 클라우드 배포, UT 피벗까지 E2E 완주"
2. 협업 체계: "단일 소유권 원칙과 중앙 집중식 충돌 관리(충돌이력.md)로 데이터 손실 0건 달성"
3. AI 활용의 현실적 모범: "AI에게 전권을 위임하지 않고, 리서치/코드 생성 보조로 활용하며 최종 검증은 엔지니어가 직접 수행"
```

---

## 8. 최종 요약

Beauty Archive의 개발 생애주기는 기획, 데이터, 백엔드, 프론트엔드가 병렬 애자일 방식으로 유기적으로 맞물려 진행되었다. Gemini와 Antigravity를 적재적소에 도구로 통제하면서, 엔지니어링 주도의 철저한 검증과 피벗을 거쳐 **"10일 만에 기획에서 실배포 및 UT 검증까지 완결한 고밀도 엔지니어링 프로젝트"**의 모범 사례를 확립하였다.
