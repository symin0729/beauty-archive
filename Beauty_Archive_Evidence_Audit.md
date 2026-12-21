# Beauty Archive 프로젝트 사실 증거 및 구현 상태 감사 보고서 (Evidence Audit)

> **프로젝트명**: Beauty Archive (뷰티 아카이브)  
> **팀명**: ROUTINERS (루티너스)  
> **발표자**: 이준형 (PM / 프론트엔드)  
> **감사 기준 버전**: PRD v5.6 (기준 문서) / MVP 고정 범위 v1.7 / 화면설계서 v5.5 / API 명세서 v3.5 / 실제 데이터베이스 & 소스 코드 / Pytest 545개 테스트 스위트  
> **감사 일자**: 2026-12-21  

---

## 1. 개요 및 증거 분류 체계

본 감사는 최종 발표자료 및 심사 대응 시 사실에 기반한 정직하고 설득력 있는 주장을 구성하기 위해 프로젝트의 기획, 데이터, 백엔드 로직, 프론트엔드 UI, AI 도구 활용, 테스트 및 성능 개선 실적을 전수 조사하고 4단계로 분류한 공식 감사 문서이다.

### 증거 분류 기준

| 분류 상태 | 정의 | 발표자료 반영 기준 |
|:---:|---|---|
| **VERIFIED** | 실제 소스 코드, 데이터베이스 레코드, 자동화 테스트, 커밋 이력으로 100% 입증됨 | 발표 핵심 성과 및 팩트로 직접 제시 |
| **PARTIALLY VERIFIED** | 백엔드/DB 등 일부 계층만 구현되었거나 조건부 실측된 사실 | 제약 조건 및 전제 사항을 명시 후 사용 |
| **UNVERIFIED** | 객관적 코드·데이터 증거가 없거나 주관적 추정에 불과한 주장 | **발표자료 사용 엄격 금지** |
| **FUTURE PLAN** | 현재 미구현 상태이며 향후 기술·사업 로드맵으로 계획된 항목 | 미래 발전 방향 및 4A 로드맵으로만 표현 |

---

## 2. 핵심 지표 및 사실 검증 결과 요약

```
========================================================================================
                         Beauty Archive 팩트 감사 요약표
========================================================================================
 1. [DB 제품 데이터]      1,600개 화장품 품목 적재 (VERIFIED)
 2. [DB 표준 성분]        2,751개 표준 고유 성분 적재 (VERIFIED)
 3. [DB 제품-성분 매핑]    59,598건 다대다(N:M) 관계 레코드 적재 (VERIFIED)
 4. [식약처 기능성 심사]   1,423건 기능성 고시/심사 데이터 매핑 (VERIFIED)
 5. [알레르기/오일류 태깅] 25종 식약처 알레르기 유발성분 / 382종 오일류 성분 분류 (VERIFIED)
 6. [자동화 테스트]       545개 pytest 수집 (544 passed, 1 skipped) (VERIFIED)
 7. [성능 개선 실측]      체감 지연시간 약 15초 -> 약 1.5초 (약 90% 단축) (PARTIALLY VERIFIED: 실측 관찰값)
 8. [EVE 챗봇 구현]       프론트엔드 모의 위젯(Mock) + 3종 질문 칩 (VERIFIED) / 실시간 API 연동 (FUTURE PLAN)
 9. [회원 및 화장대 동기화] In-place Upgrade 아키텍처 및 로컬/서버 동기화 (VERIFIED)
10. [피부 프로필 및 5축]  피부타입, 고민, 5축 밸런스 프로필 렌더링 (VERIFIED)
========================================================================================
```

---

## 3. 부문별 심층 사실 검증 및 증빙 매핑

### 3.1 기획 및 요구사항 부문

| 항목 | 주장 내용 | 검증 결과 | 근거 자료 및 코드 위치 | 상태 |
|---|---|---|---|:---:|
| **PRD 기준 버전** | PRD v5.6을 기준으로 기능 범위 확정 | PRD v5.6 및 MVP Scope v1.7과 코드 일치 확인 | `docs/planning/01_mvp-scope.md` | **VERIFIED** |
| **서비스 슬로건** | "새 화장품을 사기 전, 이미 가진 제품과 비교하다." | 브랜드 정체성 및 메인 카피로 UI 전면 반영 | `frontend/features/profile/start.html` | **VERIFIED** |
| **MVP 핵심 범위** | 화장대 등록, 루틴 5단계, 3대 기능성 중복 감지, 1:1 및 3종 비교 | Must 10개 중 9개 완전 구현, Should 7개 중 5개 구현 | `01_MVP_구현_범위_및_완성도.md` | **VERIFIED** |
| **Non-Goal 경계** | 의학적 질병 진단, 임의 안전성 점수, 단독 상업 추천 배제 | 화장품법 준수 고지 및 비의료 가이드라인 적용 | `docs/01_공통규칙.md`, `privacy.html` | **VERIFIED** |
| **문서 충돌 관리** | 브랜치 머지 시 문서 및 코드 충돌 0건 손실 해결 | `충돌이력.md`에 2026-12-12~12-21 전수 기록 | `충돌이력.md` | **VERIFIED** |

### 3.2 데이터베이스 및 데이터 엔지니어링 부문

| 항목 | 검증 수치 / 내용 | 실제 DB 실측치 (`beauty_archive.db`) | 검증 스크립트 | 상태 |
|---|---|---|---|:---:|
| **제품 마스터 (`product`)** | 1,600개 | **1,600건** (정확히 일치) | `scripts/verify_project_data.py` | **VERIFIED** |
| **전성분 마스터 (`ingredient`)** | 2,751개 | **2,751건** (정확히 일치) | `scripts/verify_project_data.py` | **VERIFIED** |
| **제품-성분 매핑 (`product_ingredient`)**| 59,598건 | **59,598건** (정확히 일치) | `scripts/verify_project_data.py` | **VERIFIED** |
| **기능성 심사 데이터 (`functional_cosmetics_claim`)** | 1,423건 | **1,423건** (정확히 일치) | `scripts/verify_project_data.py` | **VERIFIED** |
| **알레르기 유발성분 (`allergen`)** | 25종 | **25종** (식약처 고시 25종 매핑) | `data/seed/allergens.csv` | **VERIFIED** |
| **오일/지용성 분류 (`ingredient_oil_type`)** | 382종 | **382종** (4분할: 오일/유지, 에센셜, 실리콘, 가용화제) | `data/seed/ingredient_oil_types.csv` | **VERIFIED** |
| **일반 효능 태그 (`product_general_tag`)** | 트랙 B 일반 효능 적재 | **6,869건** DB 적재 완료 / UI는 보습 편중으로 보류 | `docs/planning/06_tag-b-display.md` | **PARTIALLY VERIFIED** |
| **외래키 정합성 무결성** | 고아 레코드(Orphan FK) 0건 | `check_seed.py` 무결성 검증 100% 통과 | `data/scripts/check_seed.py` | **VERIFIED** |

### 3.3 백엔드 분석 엔진 및 성능 최적화 부문

| 항목 | 주장 내용 | 검증 결과 | 근거 자료 및 코드 위치 | 상태 |
|---|---|---|---|:---:|
| **결정론적 룰 엔진** | 런타임 LLM 없이 Python 집합 연산(`Set ∩ Set`)으로 공통 성분 추출 | 환각(Hallucination) 없이 결정론적 산출 확인 | `backend/features/analysis/service.py` | **VERIFIED** |
| **판정 보류 메커니즘** | 데이터 누락 제품 비교 시 임의 추정 없이 '판정 보류' 고지 | 전성분 미확인 시 상태 플래그 분기 로직 확인 | `backend/features/analysis/repository.py` | **VERIFIED** |
| **응답시간 단축 실적** | 초기 약 15초 $\rightarrow$ 최적화 후 약 1.5초 (90% 단축) | 배치 쿼리(`get_product_facts_many`) + 인메모리 캐시 + Vercel/Supabase 서울 리전 일치 실측 관찰값 | `backend/features/analysis/service.py` (커밋 `464ef99`) | **PARTIALLY VERIFIED**<br>(실사용 관찰값 표기) |
| **N+1 쿼리 방지 테스트** | 회귀 방지용 SQL 쿼리 수 임계값 자동 검증 | SQLAlchemy `before_cursor_execute` 훅 테스트 통과 | `tests/features/analysis/test_performance.py` | **VERIFIED** |
| **PostgreSQL / SQLite 듀얼 지원** | 로컬 개발 SQLite, 클라우드 배포 PostgreSQL | SQLAlchemy 2.0 엔진 및 PgBouncer 연동 지원 | `backend/common/db.py`, `backend/common/db_settings.py` | **VERIFIED** |

### 3.4 프론트엔드 UI/UX 및 온보딩 부문

| 항목 | 주장 내용 | 검증 결과 | 근거 자료 및 코드 위치 | 상태 |
|---|---|---|---|:---:|
| **In-place Upgrade 온보딩** | 비회원 즉시 체험 후 필요 시 회원 전환 및 데이터 100% 보존 | LocalStorage $\rightarrow$ 서버 DB 마이그레이션 로직 구현 | `backend/common/migrate_vanity.py`, `start.html` | **VERIFIED** |
| **피부 프로필 및 5축 밸런스** | 피부타입, 민감도, 유수분 5축 밸런스 차트 표시 | 마이페이지 및 프로필 설정 화면 정상 렌더링 확인 | `frontend/features/profile/profile.html` | **VERIFIED** |
| **순수 상품명(`clean_name`) 전처리** | 쇼핑몰 광고성 수식어 제거로 모바일 검색 가독성 확보 | 1,260건 프로모션 텍스트 정제 및 검색 반영 | `data/seed/products.csv`, `search.html` | **VERIFIED** |
| **오일류 4분할 표시** | "오일 프리" 마케팅 혼선 방지용 4줄 분리 비교 | 오일/유지, 에센셜, 실리콘, 가용화제 행 분리 | `frontend/common/components/comparison_table.html` | **VERIFIED** |
| **디자인 시스템 표준 준수** | 6대 공통 간격 토큰 및 48px 모바일 터치 영역 | CSS 변수 `--page-px`, `--space-section` 등 통일 | `frontend/assets/css/app.css` | **VERIFIED** |

### 3.5 AI 도구 활용 (Gemini & Antigravity) 부문

| 항목 | 주장 내용 | 검증 결과 | 근거 자료 및 코드 위치 | 상태 |
|---|---|---|---|:---:|
| **Gemini 활용 범위** | 화장품법 리서치, 성분 정규화 Regex 초안, 코드 리뷰 | 기획 및 데이터 전처리 보조 도구로 실질 활용 | `docs/03_기술적_성과_및_증빙.md` | **VERIFIED** |
| **Gemini 런타임 엔진 여부** | Gemini가 핵심 성분 분석 엔진을 직접 수행함 | **허위 주장 배제**: 성분 계산은 100% Python 엔진이 수행 | `backend/features/analysis/service.py` | **VERIFIED (경계 명확화)** |
| **Vertex AI 마이그레이션** | 클라우드 전환을 위한 인터페이스 추상화 | 향후 엔터프라이즈 보안 및 SLA 대응 로드맵으로 수립 | `docs/planning/11_eve-chatbot-spec.md` | **FUTURE PLAN** |
| **Antigravity IDE 협업** | Agentic 워크플로우를 통한 풀스택 컴포넌트/테스트 구현 | IDE 실제 작업 화면 캡처 및 다중 파일 수정 이력 | `captured_screens/`, `tests/` | **VERIFIED** |
| **EVE 챗봇 구현 상태** | 프론트엔드 모의 위젯 및 3종 데모 질문 칩 제공 | 템플릿 기반 응답 + Mock 구조 / 실시간 스트리밍은 차기 과제 | `frontend/common/components/eve_widget.html` | **VERIFIED (Mock 명시)** |

### 3.6 품질 보증 및 사용자 테스트(UT) 부문

| 항목 | 주장 내용 | 검증 결과 | 근거 자료 및 코드 위치 | 상태 |
|---|---|---|---|:---:|
| **최신 자동화 테스트 통과율** | 545개 pytest 수집 중 544개 통과 (1개 PG 로컬 스킵) | 2026-12-21 실측 검증 완료 (100% 통과율) | `pytest tests/` 실측 실행 로그 | **VERIFIED** |
| **1차 심층 UT 실행** | 20~24세 여성 4명 대상 1차 사용성 테스트 진행 | 인터뷰 및 페인포인트 도출 보고서 확인 | `docs/reports/UI_UX_FEATURE_FEEDBACK_AND_RECOMMENDATION_REPORT.md` | **VERIFIED** |
| **UT 기반 피벗 반영** | 온보딩 간소화, 미연동 홈 캘린더 제거, 가격 천 단위 콤마 | 실제 프론트엔드 템플릿 수정 및 커밋 확인 | Commit `717eb65` | **VERIFIED** |

---

## 4. 발표자료 사용 금지 및 주의 표현 목록 (UNVERIFIED Guardrails)

다음 표현은 발표자료 및 슬라이드 스크립트에서 **절대 사용하지 않는다**.

1. ❌ **"성분 분석 정확도 100%"** $\rightarrow$ 올바른 표현: **"식약처 표준 데이터 기반 100% 결정론적 규칙 연산"**
2. ❌ **"모든 화장품 성분의 안전성을 완벽히 검증"** $\rightarrow$ 올바른 표현: **"공인된 식약처 고시 및 통계 기반의 팩트 정보 제공"**
3. ❌ **"개인별 피부 트러블 사전 100% 예방"** $\rightarrow$ 올바른 표현: **"고기능성 성분 중복 및 알려진 알레르기 유발성분 사전 확인 지원"**
4. ❌ **"EVE 챗봇의 실시간 생성형 AI 백엔드 스트리밍 완비"** $\rightarrow$ 올바른 표현: **"시연 안정성을 확보한 3대 핵심 질문 칩 기반 프론트엔드 모의 위젯"**
5. ❌ **"국내 모든 화장품 100% 커버"** $\rightarrow$ 올바른 표현: **"네이버쇼핑/올리브영 인기 품목 중심 1,600개 핵심 제품 데이터베이스 구축"**

---

## 5. 결론 및 심사 대응 전략

Beauty Archive는 **"과장 없는 엔지니어링 팩트와 정직한 기술적 한계 인정"**을 통해 심사위원의 신뢰를 획득한다.  
- 성분 분석은 환각 없는 결정론적 규칙 엔진으로 증명하고,
- AI(Gemini/Antigravity)는 개발 생산성을 획기적으로 향상시킨 도구로 정의하며,
- 사용자 테스트(UT)를 통해 발견한 문제를 신속히 피벗한 애자일 실행력을 입증한다.
