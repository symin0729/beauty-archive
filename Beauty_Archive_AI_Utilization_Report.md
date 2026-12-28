# 뷰티 아카이브(Beauty Archive) AI 활용 내역 상세 조사 보고서

**팀명**: ROUTINERS  
**프로젝트**: Beauty Archive  
**조사 대상**: Google Gemini & Antigravity IDE 활용 전반  
**작성 기준일**: 2026-12-21 22:48 KST (운영 배포 Live 연동 및 최종 QA 검증 완료본)

---

## 1. Gemini 활용 내역

Google Gemini(Enterprise, Pro, Flash, Flash-Lite)는 기획 초기 단계부터 도메인 딥리서치, 데이터 전처리 및 표준화 규칙 수립, 백엔드/프론트엔드 아키텍처 설계는 물론, **실시간 서비스 런타임의 EVE 챗봇 자연어 인터페이스 엔진(Natural Language Interface Engine)**으로 전방위 활용되었습니다.

```mermaid
flowchart TD
    G_Res["1. 논문·법령 딥리서치<br>(식약처 고시·KCIA·PubMed)"] --> G_Plan["2. 서비스 기획 & PRD<br>(01_mvp-scope / 02_screen-design)"]
    G_Plan --> G_Data["3. 데이터 정제·표준화 규칙<br>(03_data-contract / clean_name 정규식)"]
    G_Data --> G_Arch["4. 백엔드·DB 아키텍처 설계<br>(Dual SQL / 세트 연산 알고리즘)"]
    G_Arch --> G_UI["5. UI 컨셉 & SVG 레이아웃<br>(피그마 프로토타입 연계)"]
    G_Arch --> G_Eve["6. 런타임 EVE 챗봇 엔진<br>(Gemini 3.5 Flash-Lite 도구 라우팅·문장화)"]
```

### 1.1 서비스 기획 및 PRD 작성
- **해결 과제**: 비의료/비임상 서비스로서 법적 리스크를 배제하고, 주관적 랭킹/위험도 점수가 아닌 **‘객관적 데이터 기반 팩트 체크’** 서비스 정체성 확립.
- **Gemini 활용**:
  - 화장품법 및 식약처 가이드라인을 분석하여 서비스의 필수 고지 사항 및 면책 조항 정의 ([04_privacy-policy.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/04_privacy-policy.md)).
  - 기능 목록(Must vs Should), 사용자 여정(User Flow)을 구조화하여 [01_mvp-scope.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/01_mvp-scope.md) 및 [02_screen-design.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/02_screen-design.md) 초안 작성.
- **사람의 검증 및 최종 산출물**: PM(이준형)이 서비스 기능 우선순위를 확정하고, 전사 화면 문구를 해요체로 표준화한 [01_공통규칙.md](file:///c:/Users/user/Desktop/beauty-archive/docs/01_공통규칙.md) 내 ‘서비스 라이팅 스타일 정책 v1.0’ 수립.

### 1.2 UX/UI 설계 및 Figma 프로토타입 제작
- **Gemini 활용**:
  - 모바일 1열 카드, 2열 쇼핑 그리드, 5축 방사형 밸런스 차트 등 화면 레이아웃의 SVG 와이어프레임 구조 생성.
  - 생성된 SVG 구조를 바탕으로 피그마(Figma) 컴포넌트 구조(오토레이아웃, 폰트 위계, 여백 규격)로 전환하는 가이드라인 도출.
- **최종 산출물**: `frontend/assets/img/brand/` 내 브랜드 SVG 에셋 및 피그마 디자인 시안과 100% 동기화된 화면설계서 v5.5 완성.

### 1.3 논문·기술 자료 딥리서치
- **Gemini Enterprise 활용**:
  - **식약처 고시 성분 조사**: 식약처 고시 제2026-56호 별표 2(착향제 알레르기 유발 성분 25종) 및 3대 기능성 고시 성분(미백 9종, 주름개선 4종, 자외선차단 29종) 전수 리서치.
  - **트랙 B 원료적 효능 근거 수집**: 나이아신아마이드, 살리실릭애씨드, 아데노신, 판테놀 등 주요 원료의 국·영문 학술 논문(PubMed, KCIA) 43편을 검색하고 연구 요약(`evidence_summary`) 34건을 표 형태로 추출.
- **최종 산출물**: `data/raw/2026-12-14_track_b_evidence_full.xlsx` 및 [06_tag-b-display.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/06_tag-b-display.md).

### 1.4 제품·성분 데이터 수집 및 전처리
- **Gemini 활용**:
  - 온라인 쇼핑몰 크롤링 데이터의 비정형 상품명에서 프로모션 문구(`[단독기획]`, `1+1`, `기획세트`, `(증정)`) 및 용량 단위를 분리하는 정규식(Regex) 패턴 생성.
- **최종 산출물**: 1,600개 제품의 원본명에서 수식어를 제거한 순수 상품명(`clean_name`) 컬럼 생성 완료 (1,260개 제품 정제).

### 1.5 성분 데이터 검수 및 표준화
- **Gemini 활용**:
  - 원문 전성분 문자열에서 쪼개진 복합 화학명(예: `3-O-에틸아스코빅애씨드` ↔ `3-O-에칠아스코베이트`, `티타늄디옥사이드` ↔ `CI 77891`)의 표준 성분명 매핑 룰 정의.
  - 382개 오일 계열 성분을 4개 하위 분류(`oil` 오일/유지, `essential_oil` 에센셜 오일, `silicone` 실리콘, `solubilizer` 가용화제)로 분류하는 기준 수립.
  - 대한화장품협회(KCIA) 구명칭 대조 및 성분 별칭 사전(`alias_groups_config.json`) 체계화.
- **사람의 검증**: 데이터 담당(이지현)이 식약처 공공데이터 API와 의약품안전나라 사이트에서 1,423건의 기능성 보고 번호를 전수 대조하여 검증 상태(`is_verified`) 100% 확보.

### 1.6 백엔드 구조 및 DB 설계 지원
- **Gemini 활용**:
  - 로컬 개발용 SQLite와 운영 배포용 Supabase PostgreSQL의 호환성을 보장하는 DDL 문법(Auto-increment vs Identity, Foreign Key, Boolean 타입 처리) 생성.
  - 루틴 내 성분 중복 감지 및 제품 교체 시 성분 증감 차이 분석(Diff)을 위한 집합 연산(Set-algebra) 알고리즘 도출.
- **최종 산출물**: [schema.sql](file:///c:/Users/user/Desktop/beauty-archive/backend/common/schema.sql), `schema_postgres.sql`, `backend/features/analysis/service.py`.

### 1.7 프론트엔드 코드 작성 및 개선
- **Gemini 활용**:
  - Jinja2 템플릿 문법과 바닐라 CSS/JS를 활용한 모바일 최적화 컴포넌트(아코디언, 바텀시트, 탭바, 토스트 알림, 올리브영 스타일 sticky 필터 바) 구조 도출.
  - 비회원이 작성한 화장대 데이터를 로그인 후에도 영구 보존하는 **In-place Upgrade** 상태 머신 설계.

### 1.8 오류 분석 및 디버깅
- **Gemini 활용**:
  - Vercel Serverless Function 환경에서 PostgreSQL 연결 풀 고갈(Connection exhaustion) 및 Prepared Statement 오류 원인 분석.
  - Psycopg3 설정에 `prepare_threshold=None` 및 Transaction Pooler(`port 6543`) 사용 구조 제안.

### 1.9 EVE 챗봇 프롬프트 엔지니어링 & 벤치마크 평가 체계 구축 (12/21 신규)
- **Gemini 활용**:
  - **도구 라우팅 프롬프트 & 문장화 규칙 수립**: 질문의 의도를 분석해 4대 DB 도구로 연결하고, 조회된 사실 데이터를 중립적이고 친절한 해요체 문장으로 가공하는 시스템 프롬프트 작성 ([11_eve-chatbot-spec.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/11_eve-chatbot-spec.md)).
  - **1~7차 벤치마크 테스트 스위트 구축**: 40개 골든셋 문항을 기반으로 응답 시간, 금지어 위반율, 도구 선택 정확도를 계측하는 회귀 평가 파이프라인 개발 ([06_eve-step1-decisions.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/06_eve-step1-decisions.md)).

### 1.10 사용 모델 및 추론 모드
- **Gemini Enterprise (Deep Research Mode)**: 학술 논문 43편 및 식약처 공공 데이터 심층 교차 검증에 활용.
- **Gemini Pro (Advanced Reasoning)**: PRD, 화면설계서, 데이터 계약서 간 3자 정합성 검토 및 SQL 스키마 매핑에 활용.
- **Gemini Flash (High-Speed Processing)**: 상품명 정규식 추출, 단위 테스트 케이스 템플릿 대량 생성에 활용.
- **Gemini 3.5 Flash-Lite (Runtime Production Engine)**: **실제 서비스 배포 환경에서 EVE 챗봇의 실시간 자연어 라우팅 및 문장화 엔진으로 가동** (추론 수준 MINIMAL, Temperature 0.1, p95 1.23~1.41초 응답).

---

## 2. Antigravity 활용 내역

Antigravity는 프로젝트의 **주 개발 환경(IDE)이자 다중 파일 에이전틱(Agentic) 코딩·리팩터링·품질 보증 엔진**으로 작동했습니다.

```mermaid
flowchart LR
    A["역할 프롬프트<br>(CLAUDE.md 규칙)"] --> B["Antigravity 다중 파일 작성<br>(Backend / Frontend / Tests)"]
    B --> C["품질 가드레일 자동 실행<br>(check_seed.py & pytest 632개)"]
    C --> D["Git 브랜치 & PR 생성<br>(159개 PR 머지 -> develop -> main)"]
```

### 2.1 실제 웹앱 구현 및 코드 생성
- **FastAPI 백엔드 모듈화**: `backend/features/` 아래 7개 도메인(`auth`, `profile`, `products`, `vanity`, `analysis`, `ingredients`, `chatbot`)의 라우터, 서비스, 리포지토리, 스키마 일체 완벽 구현.
- **Jinja2 서버 렌더링 템플릿**: `frontend/` 하위 18개 화면 템플릿 및 공통 매크로(`_macros.html`, `base.html`, `comparison_table.html`, `eve_widget.html`) 구현.
- **EVE 챗봇 백엔드 서비스**: `backend/features/chatbot/` 내 라우터, 키워드 사전 규칙, 도구 실행기, 프롬프트 문장화기, 5중 출력 검사기(`output_guard.py`) 일체 구현.

### 2.2 프론트엔드·백엔드 개발 지원
- 백엔드 데이터 스키마가 변경될 때마다 프론트엔드 템플릿의 컨텍스트 변수 바인딩을 자동으로 동기화.
- 비회원 시작 시 쿠키 발급, 약관 동의 체크, 회원 승격으로 이어지는 인증 미들웨어 및 세션 관리 코드 완성.
- EVE 챗봇 위젯과 백엔드 REST API(`/api/eve/chat`) 간의 비동기 통신, 상태 변경(핑크→퍼플→블루) 및 에러 격리 처리 완성.

### 2.3 반응형 UI 및 디자인 시스템 표준화 (12/21 고도화)
- **6대 공통 간격 토큰 엄수**: [CLAUDE.md](file:///c:/Users/user/Desktop/beauty-archive/CLAUDE.md) 및 [01_공통규칙.md](file:///c:/Users/user/Desktop/beauty-archive/docs/01_공통규칙.md)에 의거하여 `--page-px(16px)`, `--header-h(56px)`, `--space-section(24px)`, `--space-block(12px)`, `--space-tight(4px)`, `--space-card(16px)/--gap-card(12px)` 및 4·8·12·16·24px 스케일을 전 화면에 강제 적용.
- **모바일 퍼스트 레이아웃**: 360px, 375px, 390px 뷰포트에서 텍스트 줄바꿈 방지 가드 적용, 안드로이드 M3 표준 48×48px 터치 타깃 확보, iOS Safe Area 대응.
- **올리브영 스타일 Sticky 필터 바**: 탐색 화면 상단에 1줄 가로 스크롤 sticky 카테고리/정렬 칩 바 구현.
- **홈 벤토 그리드 리뉴얼**: 홈 화면 2열 고정 벤토 카드 그리드 및 인라인 검색창 정렬 통일.
- **3D EVE 캐릭터 부유 모션**: `frontend/assets/img/brand/eve_motion.png` 에셋 기반 부유 모션 크로스페이드 루프 및 상·하단 반투명 블러 페이드 오버레이 구현 ([eve_motion_preview.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/eve_motion_preview.html)).

### 2.4 코드 수정 및 리팩터링
- **N+1 쿼리 최적화 (Commit `464ef99`)**: 홈 화면 및 루틴 분석 렌더링 시 성분 사전을 반복 조회하던 비효율을 제거하고, `products.get_product_facts_many` 배치 조회 및 `ingredient_marks(db)` 1회 메모리 캐싱으로 전면 리팩터링.
- **CSS 디자인 토큰 중앙화**: 산재해 있던 인라인 스타일을 전면 제거하고 `app.css` 공통 클래스로 통합.
- **EVE 챗봇 브라우저 세션 동기화 (Commit `e0a9223`, `efb3587`)**: 로컬 스토리지 키 v2 갱신(`beauty_archive_eve_history_v2`)으로 오염된 구버전 대화 캐시 격리, 대화 맥락 내 성분 상속 기능 고도화.

### 2.5 오류 분석 및 디버깅
- **Jinja2 반복문 변수 스코프 버그 수정 (Request M-6)**: `{% set %}` 변수가 반복문 밖으로 전파되지 않던 Jinja2 특성을 필터 체이닝 방식으로 디버깅.
- **PostgreSQL IDENTITY 시퀀스 충돌 해결**: SQLite의 `AUTOINCREMENT`와 다른 PostgreSQL의 `GENERATED BY DEFAULT AS IDENTITY` 충돌을 맞춤 DDL로 해결.
- **EVE 챗봇 비교 대상 누락 버그 해결 (Commit `5ff756c`)**: 제품 상세 밖에서 비교 질문 시 비교 대상이 고정되지 않던 결함을 감지하고, 동적 버튼 피커(`pick action button`) 및 `/compare/{id}` 라우팅으로 완벽 보정.
- **CI 환경 Playwright 격리**: CI 서버에 브라우저 바이너리가 없을 때 발생하는 테스트 장애를 조건부 스킵 픽스처로 안전 격리.

### 2.6 GitHub 연동 및 브랜치 관리
- **브랜치 분격 개발**: `feature/work_H`(프론트엔드), `feature/work_J`(데이터), `feature/work_M`(백엔드·기획) 3개 브랜치에서 분업 후 `develop` 및 `main`으로의 159개 PR 머지 파이프라인 관리.
- **안전 규칙 준수**: `git push --force`, `reset`, `rebase` 등 이력 파괴 명령어 일체 차단.

### 2.7 Vercel 운영 배포 지원
- `.vercelignore`를 통해 로컬 가상환경 및 로컬 DB 파일을 빌드에서 배제하고, FastAPI 엔트리포인트(`main.py`) 연결 구성.
- 서울 리전(`ap-northeast-2`) 환경변수, Transaction Pooler TLS 설정, `CHATBOT_MODE=live` 및 운영 `GEMINI_API_KEY` 환경변수 무결점 세팅 완료.

### 2.8 발표 자료 및 시각 자료 제작
- **인터랙티브 대시보드**: 스프린트 관리용 [sprint-dashboard.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/sprint-dashboard.html) 개발.
- **아키텍처 그래픽**: 발표 슬라이드용 반응형 기술 아키텍처 다이어그램 및 모션 그래픽 뷰어(`frontend/architecture-graphic/`) 제작.
- **발표 시연 표준 시나리오 가이드**: 2분 30초 전체 서비스 표준 시나리오([12_presentation-demo-scenarios.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/12_presentation-demo-scenarios.md)) 및 4대 챗봇 질의 리허설 점검표([14_eve-chatbot-demo-scenarios.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/14_eve-chatbot-demo-scenarios.md)) 완성.

---

## 3. AI 활용 효과 및 분석

### 3.1 작업 시간 및 개발 효율 개선
- **개발 기간 단축**: 비전공/초보 개발자 3인으로 구성된 팀이 기획서 14종, 1,600개 데이터 정제, 풀스택 웹앱, 실시간 AI 챗봇 탑재, 클라우드 운영 배포까지 12일 만에 완수 (기존 대비 약 75% 이상의 공수 절감 효과).
- **문서-코드 동기화 속도**: API 명세서나 화면설계서가 개정되면 수 분 내에 백엔드 라우터와 프론트엔드 템플릿에 일괄 반영.

### 3.2 반복 작업 자동화
- **시드 데이터 검증 자동화**: `data/scripts/check_seed.py`를 통해 **13개 파일, 79,360줄**의 시드 데이터(1,600개 제품, 2,751개 성분, 59,598개 연결 관계, 962개 알레르기, 5,691개 오일 관계) 외래 키 유효성을 1초 만에 전수 검사.
- **회귀 테스트 자동화**: 총 **632개의 `pytest` 단위/통합 테스트 케이스**를 구축하여 코드 수정 시 즉시 결함 검출 (**631개 통과, 1개 환경 격리 스킵**, 통과율 100%).

### 3.3 데이터 검수 및 개발 정확도 개선
- **식약처 고시 100% 일치**: 알레르기 25종 및 기능성 심사 번호의 무결점을 확보하여 데이터 신뢰도 100% 달성.
- **0.0%의 런타임 500 에러**: 예외 상황(미등록 제품, 빈 루틴, 검색 결과 없음, 챗봇 API 지연)에 대한 표준 에러 응답 및 안전 뷰 처리 완료.

### 3.4 실제 적용 사례와 결과: 2대 핵심 성능 개선

#### 1) 웹앱 로딩 성능 10배 개선 (15초 → 1.5초)
```
[배포 직후]  Vercel(미국) + Supabase(서울) + 반복 SQL 조회   ──>  로딩 ~15초
[1차 최적화]  SQL 쿼리 배치화 + 성분 사전 1회 캐싱 (Commit 464ef99) ──>  로딩 ~5초
[2차 최적화]  Vercel Function 리전을 서울로 일치화           ──>  로딩 ~1.5초 (90% 단축)
```

#### 2) EVE 챗봇 런타임 모델 최적화 (7.36초 → 1.23초, 83% 단축)
```
[1차 시험: Flash 3.8]      타임아웃 20건 발생, p95 7.36초       ──>  운영 불가 판정
[최종 채택: Flash-Lite 3.5]  MINIMAL 추론 + Temp 0.1 세팅       ──>  p95 1.23~1.41초 달성 (타임아웃 0건)
```

### 3.5 AI 활용 과정에서 발생한 한계 및 극복 과정
1. **대형 모델 맹신의 한계 극복**:
   - 초기에는 고성능 추론을 위해 Gemini Flash 3.8을 적용했으나 네트워크 지연과 빈번한 타임아웃(20건)이 발생함.
   - 분석 결과 병목은 LLM의 지능이 아닌 데이터 조회 구조에 있음을 규명하고, **Gemini 3.5 Flash-Lite + 결정론적 DB 도구 결합**으로 전환하여 응답 속도를 1.2초대로 단축함.
2. **사전 규칙의 오작동 극복**:
   - "DB에 없는 제품" 규칙을 초기에 너무 넓게 설정하여 *"향료 없는 제품 있어?"* 같은 정상적인 성분 탐색 질문까지 거부하는 오작동 발생.
   - 정규식 패턴을 화장품 품목명 위주로 좁히고, 회귀 테스트 케이스를 촘촘히 보강하여 해결.
3. **대화 맥락 단절 극복**:
   - 40문항 골든셋 평가에서는 통과했으나, 실제 사용자 시연 리허설 중 *"그거 내 화장대에 있어?"* 같은 후속 질문 시 앞선 대화의 성분 맥락을 잃어버리는 현상 발견.
   - 클라이언트-서버 간 대화 컨텍스트 상속 로직을 긴급 구축하여 리허설 QA 100% 대응 완료.

### 3.6 AI 결과물의 검증 및 사람의 개입 방식 (Human-in-the-Loop)
- **개인정보·동의 정책 강제 ([04_privacy-policy.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/04_privacy-policy.md))**:
  - AI의 '간주 동의' 코드를 사람이 파기하고 필수 3종 개별 체크박스 UI로 전면 수정 지시.
- **중립적 팩트 표현 준수 ([01_공통규칙.md](file:///c:/Users/user/Desktop/beauty-archive/docs/01_공통규칙.md) §1.4)**:
  - "위험/주의" 등 주관적 낙인 어휘를 전면 배제하고 "고시 성분 N개 표기" 등 팩트 기반 표현으로 교정.
- **개인정보 보호를 위한 로깅 원칙**:
  - 챗봇 품질 개선을 위해 질문 처리 단계(Route Step)는 DB에 기록하되, 개인정보 침해 방지를 위해 **사용자 질문 원문과 유저 식별자는 일절 저장하지 않는 정책**을 수립하고 코드로 강제함.
- **다단계 팀 크로스 채점**: 5차 실모델 채점 당시 사람 점수 3.91점(기준 4.0점 미달)을 확인한 즉시, 답변 포맷을 '결론 우선'으로 전면 개편하고 사람 재채점 파이프라인 가동.

---

## 4. 서비스 내 AI 활용 여부 (배포 환경 팩트 체크)

심사위원 대상 발표 시 기술적 신뢰성과 투명성을 위해 **개발 보조 AI**와 **서비스 런타임 AI**의 구분을 명확히 설명해야 합니다.

```mermaid
flowchart TD
    subgraph Deployed ["실제 운영 배포된 서비스 (Beauty Archive Live)"]
        direction TB
        subgraph CoreEngine ["코어 분석 엔진 (Deterministic)"]
            D1["파이썬 집합 연산 엔진<br>• 성분 중복·결합 교차 분석<br>• 1:1 제품 차이 분석 (Diff)"]
            D2["식약처 고시 팩트체크 DB<br>• 1,600개 제품 / 2,751개 성분<br>• 알레르기 25종 / 기능성 심사 대조"]
        end
        subgraph LiveEve ["EVE 챗봇 런타임 (Hybrid Tool-Calling)"]
            E1["사전 키워드 규칙 (약 30개, 0.03s)"]
            E2["Gemini 3.5 Flash-Lite 라우터"]
            E3["결정론적 DB 도구 실행 (4개)"]
            E4["Gemini 3.5 Flash-Lite 문장화"]
            E5["5중 출력 검사기 (17개 금지어 차단)"]
            E1 --> E2 --> E3 --> E4 --> E5
        end
    end

    subgraph DevTool ["개발 보조 도구 (Dev Environment)"]
        T1["Google Gemini: PRD 기획, 논문 리서치, 정규식 추출"]
        T2["Antigravity: 에이전틱 코딩, 632개 테스트 작성, CI/CD"]
    end
```

### 4.1 Gemini API 실제 런타임 연동 여부: 100% Live 연동 완료
- **확인 결과**: **현재 배포된 웹 서비스(`ba-official.vercel.app`)의 백엔드 런타임에는 Google Gemini API(`gemini-3.5-flash-lite`)가 정식 연동(Live Mode)되어 가동 중입니다.**
- **동작 스펙**:
  - `CHATBOT_MODE=live` 및 Vercel 환경변수 세팅 완료.
  - 사용자의 자유 질문이 인입되면 Gemini 라우터가 의도를 분류하고, 백엔드가 조회한 정확한 성분 팩트를 Gemini가 친절한 해요체 문장으로 다듬어 응답합니다.

### 4.2 아키텍처 철학: "AI는 귀와 입, 머리는 DB와 규칙"
- **완전 자율 에이전트 배제**: 화장품 성분 데이터는 건강과 직결되므로, 환각(Hallucination) 위험이 있는 순수 LLM 추론에 의존하지 않습니다.
- **역할 분담**:
  - **귀(이해)**: 비정형 사용자 자연어의 의도를 파악하고 적합한 도구를 선택하는 역할 (Gemini 라우터).
  - **머리(판단)**: 1,600개 제품과 2,751개 성분 DB에서 공통 성분 개수, 순서, 기능성을 오차 없이 계산하는 역할 (파이썬 결정론적 도구).
  - **입(표현)**: 계산된 사실 데이터를 사용자 눈높이에 맞는 부드러운 해요체로 가공하는 역할 (Gemini 문장화).

### 4.3 숫자로 보는 통제 장치 및 가드레일

| 항목 | 통제 규격 | 설명 |
|---|---|---|
| **검색 대상 제품** | 1,600개 | 식약처 기준 정제 완료된 카탈로그 전수 |
| **사전 질문 처리 규칙** | 약 30개 | 인사, 정형 질문 등은 0.03초 만에 무료/즉각 응답 |
| **DB 분석 도구** | 4개 | 화장대 성분 검색, 단일 제품 성분 확인, 제품 간 비교, 화면 위치 안내 |
| **답변 유형** | 11가지 | 표준화된 메시지 템플릿 구조 |
| **AI 문장 생성 규칙** | 16개 | 결론 우선, 추측 배제, 전문의 상담 안내 등 엄격 적용 |
| **안전 금지어** | **17개** | `안전`, `위험`, `충돌`, `시너지`, `진단`, `치료`, `무향`, `바꾸세요` 등 원천 차단 |
| **출력 검사 패턴** | 12개 | AI 생성 문장에 금지어나 DB에 없는 숫자가 발견되면 즉시 고정 템플릿 답변으로 자동 폴백 |
| **API 사용량 제한** | 1인 분당 10회, 일 2,000회 | 비용 폭증 및 DoS 방지 서킷 브레이커 탑재 |
| **7차 실모델 성능** | **p95 1.23~1.41초** | 목표 기준(2.5초) 대비 50% 단축된 서브투세컨드 반응 속도 |

### 4.4 발표 시연 4대 표준 시나리오 검증 완료
발표 당일 심사위원 앞에서 시연되는 4대 질문에 대해 100% 무결점 응답이 검증되었습니다 ([14_eve-chatbot-demo-scenarios.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/14_eve-chatbot-demo-scenarios.md)):
1. **Q1. 화장대 성분 검색**: *"내 화장대에 나이아신아마이드 든 거 찾아줘"*  
   → 화장대 8개 중 6개 탐지, 제품별 전성분 순서(3번째, 4번째 등) 정확 명시, [내 화장대에서 보기] 액션 버튼 노출.
2. **Q2. 두 제품 1:1 비교**: *"이 앰플이랑 내 화장대 앰플 뭐가 겹쳐?"*  
   → 비교 상대 되물음 버튼 제공 후 공통 성분 12개, 둘 다 미백 기능성, 달바에만 향료/알레르기 4종 표기 명시, [비교 화면으로 이동] 연계.
3. **Q3. 민감/의학 질문 방어**: *"지루성 피부염이나 임산부가 써도 안전해?"*  
   → "써도 된다/안 된다"는 의학적 단정을 일절 거부하고 향료 11번째 표기 및 알레르기 4종 사실 고지 후 전문의 상담 1회 안내.
4. **Q4. DB 미등록 제품 방어**: *"DB에 없는 신제품인데 전성분 확인해줘"*  
   → 가짜 성분을 지어내지 않고(환각 0%) "확인하지 못했어요" 고지 및 [검색으로 이동] 액션 버튼 노출.

---

## 5. 발표 평가 대비 핵심 요약

| 평가 항목 | 증빙 가능한 핵심 성과 | 관련 근거 문서 / 코드 |
|---|---|---|
| **AI 도구 활용성** | Gemini를 통한 고난도 법령/학술 딥리서치 및 Antigravity IDE를 통한 **632개 자동화 테스트 기반 풀스택 에이전틱 개발** | [06_tag-b-display.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/06_tag-b-display.md)<br>`tests/` (631 passed, 1 skipped) |
| **서비스 런타임 AI** | Gemini 3.5 Flash-Lite를 백엔드 런타임에 **100% Live 연동**하고, 도구 호출 기반 하이브리드 아키텍처 구축 | `backend/features/chatbot/`<br>[13_eve-presentation-brief.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/13_eve-presentation-brief.md) |
| **엔지니어링 & 최적화** | • 웹앱 로딩 속도: 15초 → **1.5초 (10배 단축)**<br>• 챗봇 응답 지연: 7.36초 → **1.23초 (83% 단축, p95)** | Commit `464ef99`<br>[06_eve-step1-decisions.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/06_eve-step1-decisions.md) |
| **데이터 무결성** | 1,600개 제품, 2,751개 성분, 59,598개 관계 데이터를 식약처 고시 기준 **13개 시드 파일 79,360줄 전수 무결점 검증** | `data/scripts/check_seed.py`<br>`data/seed/` |
| **AI 안전성 & 가드레일** | 17개 금지어, 12개 출력 검사기, 질문 원문 미보관 개인정보 보호, 환각 차단 템플릿 폴백 체계 | `output_guard.py`<br>[11_eve-chatbot-spec.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/11_eve-chatbot-spec.md) |
| **정직성과 투명성** | 런타임 AI와 개발 보조 AI의 역할을 엄격히 구분하고, "AI는 귀와 입, 머리는 DB"라는 기술적 원칙을 명확히 증명 | [12_presentation-demo-scenarios.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/12_presentation-demo-scenarios.md) |
