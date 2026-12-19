# [조사 보고서 01] MVP 구현 범위 및 완성도 검증

> **문서 번호**: REPORT-01  
> **프로젝트명**: Beauty Archive (뷰티 아카이브)  
> **팀명**: ROUTINERS  
> **작성 일자**: 2026-12-19  
> **기준 버전**: PRD v5.6, MVP 고정 범위(01_mvp-scope.md v1.7), 화면설계서 v5.5, API 명세서 v3.5, 실제 배포 코드

---

## 1. 조사 목적

본 조사는 최초 기획 및 승인 기준 문서(PRD v5.6, `docs/planning/01_mvp-scope.md`)에서 정의한 MVP 요구사항과 실제 개발·배포된 소스 코드의 기능을 1:1로 정밀 대조하여, **Beauty Archive 서비스의 실제 구현 완성도를 객관적으로 검증하고 발표용 근거를 확립**하는 것을 목적으로 한다.

---

## 2. 조사 기준 및 참고 자료

1. **기획 및 정책 기준**:
   - `docs/planning/01_mvp-scope.md` (MVP 고정 범위 v1.7)
   - `docs/planning/02_screen-design.md` (화면설계서 v5.5)
   - `docs/01_공통규칙.md` (서비스 공통 규칙 및 라이팅 정책 v1.0)
2. **기술 및 구현 기준**:
   - `docs/02_api-spec.md` (API 명세서 v3.5)
   - `docs/03_data-contract.md` (데이터 계약서 v0.13)
   - 백엔드 라우터 및 서비스 코드 (`backend/features/*`)
   - 프론트엔드 템플릿 및 스타일 (`frontend/features/*`, `frontend/assets/css/*`)
   - 자동화 회귀 테스트 스위트 (`tests/`, 340개 테스트 케이스: 로컬 339개 패스 / 1개 PG 통합 스킵)

---

## 3. 핵심 조사 결과 요약

```mermaid
pie title MVP 요구사항 구현 현황 (Must 10개 + Should 7개 평가 대상 기준)
    "완전 구현 (Completed)" : 14
    "부분 구현 / UI 대기 (Partial)" : 3
```

- **Must 요구사항 달성률**: PRD v5.6 / MVP Scope 기준 Must 11개 항목 중 M6(회원 피부 프로필 관리)은 기획 결정에 따라 Should(S8)로 전환되었으며, 실질 Must 10개 항목 중 **9개 완전 완료(90.0%)**, **1개 부분 완료(M11 트랙 B 일반 효능 - 백엔드/DB 구축 완료, UI는 보습 편중 이슈로 준비 중 유지)**.
- **Should 요구사항 달성률**: Should 9개 항목 중 S1(기능성 중복), S2(교체 분석)는 기획 과정에서 Must(M4, M10)로 승격되어 제외하고, 실질 Should 7개 항목 중 **5개 완전 완료(71.4%)**, **2개 부분 완료(S3 근거 상세 화면, S6 카카오 소셜 로그인)**.
- **데이터베이스 규모 및 무결성**: 1,600개 화장품, 2,751개 전성분, 59,598개 제품-성분 매핑 레코드, 식약처 기능성 심사 관련 데이터 1,423건 100% 외래키 무결성 검증 완료.
- **테스트 통과율**: 총 **340개 `pytest` 테스트 중 339개 통과 (1개 PostgreSQL 통합 테스트는 로컬 환경 스킵)**.

---

## 4. 상세 분석

### 4.1 핵심 가치 및 MVP 목표 범위 구분
1. **문제 정의**: 소비자가 겪는 성분 중복(레티놀+고기능성 과다 배합), 알레르기 유발 성분 미확인, 모호한 마케팅 용어("오일 프리", "무향")의 혼란을 객관적 데이터로 해소.
2. **MVP 구현 확정 범위 (Confirmed MVP)**:
   - 제품 검색 및 화장대/루틴 5단계 등록 관리
   - 식약처 고시 기반 3대 기능성(미백/주름/자외선) 중복 자동 감지
   - 신규 제품 교체 시뮬레이션 및 2~3종 제품 간 성분/오일류/알레르기 비교
   - 분석 근거 및 데이터 상태 4종 표시
3. **MVP 제외 범위 (Non-MVP / Post-MVP — 절대 구현으로 오인 금지)**:
   - ❌ 질병·피부 진단 및 맞춤 처방 (화장품법상 의학적 오인 방지)
   - ❌ 주관적 유해도/안전성 점수 (0~100점 등 사설 등급 배제)
   - ❌ 자동 대체 상품 추천 알고리즘 (MVP 이후)
   - ❌ OCR 카메라 실시간 영수증/단상자 인식 및 바코드 스캔 (MVP 이후)

---

### 4.2 기능별 구현 상태 및 인수 조건 전수 검증

#### ① Must 요구사항 (M1 ~ M11)
| ID | 기능명 | PRD / MVP 고정 범위 요구사항 | 실제 구현 상태 | 확인 근거 (코드/화면/문서) | 비고 |
|:---:|:---|:---|:---:|:---|:---|
| **M1** | 제품 검색 | • 브랜드/제품명 검색<br>• 미등록 제품 안내 | **완료** | `backend/features/products/pages.py`<br>`frontend/features/products/search.html` | 실시간 자동완성 및 순수 상품명(`clean_name`) 매칭 지원 |
| **M2** | 내 화장대 등록/관리 | • 보유 제품 카테고리별 등록/삭제<br>• 빈 화장대 가이드 | **완료** | `backend/features/vanity/routes.py`<br>`frontend/features/vanity/vanity.html` | 다중 선택 삭제, 삭제 전 컨펌 모달 지원 |
| **M3** | 내 루틴 (5단계 슬롯) | • 메인/서브1/서브2 루틴<br>• 클렌저~선케어 5슬롯 자동 매핑 | **완료** | `backend/features/vanity/service.py`<br>`frontend/features/vanity/vanity.html` | 루틴별 제품 중복 허용 및 슬롯 교체 인터랙션 |
| **M4** | 루틴 분석 #1 (중복 감지) | • 기능성 성분 중복 감지<br>• 공통 성분 접기/펼치기 | **완료** | `backend/features/analysis/service.py`<br>`frontend/features/analysis/result.html` | 식약처 고시 3대 기능성 태그 및 주성분 기준 중복 판정 |
| **M5** | 결과 상태 4종 & 누락 안내 | • 팩트 기반 상태 안내<br>• 전성분 누락 제품 고지 | **완료** | `result.html`<br>`tests/features/analysis/` | '유의/위험' 주관적 단어 배제, 팩트 수치 표시 |
| **M6** | 회원 피부 프로필 관리 | • 피부타입/고민 설정<br>• 비회원 선택적 이용 | **Should 전환 (S8)** | `docs/planning/01_mvp-scope.md` | 12-12 기획 결정으로 Should S8로 이동 (S8에서 완료) |
| **M7** | 시작 화면 및 이용 동의 | • 필수 동의 체크박스 2종<br>• 개인정보 처리방침 고지 | **완료** | `backend/features/profile/start.html`<br>`frontend/features/profile/privacy.html` | 개인정보보호법 준수 (직접 체크 방식, 내 정보 삭제 지원) |
| **M8** | 제품 간 비교 표 (최대 3개) | • 2~3개 제품 나란히 비교<br>• 오일류 4줄, 향료, 전성분 하이라이트 | **완료** | `frontend/common/components/comparison_table.html`<br>`frontend/features/analysis/compare.html` | 🟣 기능성 성분, 🟡 공통 성분 시각적 하이라이트 및 3줄 핵심 요약 제공 |
| **M9** | 홈/탐색 및 제품 상세 | • 홈 대시보드(루틴 요약)<br>• 탐색(둘러보기) 및 제품 상세 | **완료** | `frontend/features/home/home.html`<br>`frontend/features/products/detail.html` | 5개 하단 탭 네비게이션 체제 구축 완료 |
| **M10** | 루틴 교체 분석 #2·#3 | • 기존 루틴 제품 1개를 새 제품으로 교체 시뮬레이션 | **완료** | `backend/features/analysis/service.py`<br>`frontend/features/analysis/replace.html` | 교체 전/후 기능성 중복 비교(Summary 3줄 제공) |
| **M11** | 트랙 B 원료적 효능 표시 | • 식약처 외 일반 효능(보습/진정 등) 문헌 근거 표시 | **부분 완료 (서버 완료 / 화면 보류)** | `backend/features/ingredients/service.py`<br>`docs/planning/06_tag-b-display.md` | 백엔드 API(`general_tags`) 및 DB 적재 완료, 보습 편중(75%)으로 UI는 '준비 중' 유지 |

---

#### ② Should 요구사항 (S1 ~ S9 전수 점검)
| ID | 기능명 | PRD / MVP 요구사항 | 실제 구현 상태 | 확인 근거 (코드/화면/문서) | 비고 |
|:---:|:---|:---|:---:|:---|:---|
| **S1** | 트랙 A 기능성 중복 계산 | 루틴 분석 내 기능성 중복 계산 | **Must 승격 (M4 통합)** | `docs/planning/01_mvp-scope.md` | 12-13 결정표 J1에 따라 Must M4로 통합 완료 |
| **S2** | 루틴 교체 및 A/B 비교 | 교체 분석 및 직접 선택 비교 | **Must 승격 (M10 통합)** | `docs/planning/01_mvp-scope.md` | 12-13 Must M10으로 통합 완료 |
| **S3** | 근거·출처 상세 화면 (`evidence`) | 성분 문헌 및 출처 상세 확인 | **부분 완료** | `backend/features/products/routes.py` | API 상 `evidences` 데이터 반환 및 아코디언 제공, 독립 상세 페이지는 미구현 |
| **S4** | 결과 데이터·규칙 버전 보존 | 분석/비교 스냅샷 및 규칙 버전 보존 (AC-10) | **완료** | `backend/models.py`<br>`backend/features/analysis/repository.py` | `analysis_run`, `comparison_run` 스냅샷 저장 및 API 반환 |
| **S5** | Vercel 배포 + Supabase | 클라우드 환경 배포 및 DB 연동 | **완료** | `docs/04_vercel-supabase-guide.md` | Vercel Function + Supabase PostgreSQL (서울 리전 `ap-northeast-2`) 연동 |
| **S6** | 카카오 소셜 로그인 | 카카오 OAuth 2.0 간편 로그인 연동 | **부분 완료** | `backend/features/auth/service.py`<br>`frontend/features/auth/` | OAuth 라우트 및 개발용 모의 세션 처리 완료, 프로덕션 카카오 공식 키 설정 대기 |
| **S7** | 내 기록 목록 화면 (S-04) | 분석/비교 이력 재조회 및 삭제 | **완료** | `frontend/features/analysis/history.html`<br>`frontend/features/profile/me.html` | `/history` 화면 및 마이 아카이브 최근 5건 직관적 렌더링, 개별 삭제 지원 |
| **S8** | 회원 피부 프로필 관리 (S-00-1) | 피부타입, 민감도, 고민 설정 | **완료** | `backend/features/profile/pages.py`<br>`frontend/features/profile/profile.html` | 비회원 즉시 홈 진입 보장 + 회원 전환 시 In-place Upgrade 데이터 보존 |
| **S9** | 성분 아카이브 (사전) | 성분 검색 및 성분 상세 정보 | **완료** | `frontend/features/ingredients/search.html`<br>`frontend/features/ingredients/detail.html` | 식약처 고시 28개 성분 사전 및 함유 제품 역추적 기능 정상 동작 |

---

## 5. 기획 대비 변경·제외 및 추가된 사항

### 5.1 기획에서 제외되거나 보류된 기능 (De-scoped)
1. **홈 화면 미니 캘린더(다이어리) 위젯**:
   - *사유*: 마이페이지 데이터 모델과의 미연동으로 인한 더미 UI 전락 위험 및 핵심 가치(성분 분석) 집중을 위해 12/19 전면 제거 (Commit `717eb65`).
2. **트랙 B 원료 효능 루틴 분석 카운팅**:
   - *사유*: 보습 성분이 전체 75%에 달해 과도한 중복 알림을 유발하므로 루틴 중복 카운트에서 제외하고 학술 팩트 표시로 한정.
3. **간주 동의(Implied Consent) 방식**:
   - *사유*: 개인정보보호법 제22조 준수를 위해 사용자가 직접 체크하는 독립 체크박스 방식으로 전면 수정.

### 5.2 계획에 없었으나 완성도를 위해 추가된 기능 (Added Value)
1. **In-place Upgrade 아키텍처**: 비회원으로 작성한 화장대/루틴 데이터를 회원 가입 시 유실 없이 100% 영구 보존.
2. **순수 상품명(`clean_name`) 전처리**: 쇼핑몰 프로모션 수식어 1,260건을 정제하여 모바일 검색 가독성 극대화.
3. **오일류 4분할 세분화**: "오일 프리" 마케팅의 왜곡을 방지하기 위해 오일/유지, 에센셜 오일, 실리콘, 가용화제로 4줄 분리 표시.
4. **EVE 챗봇 모의 위젯 (Mock Widget)**: 3대 대표 질문 칩 기반 시연 안전성 확보.

---

## 6. 확인된 사실과 미확정 사항

### 확인된 사실 (Verified Facts)
- 1,600개 제품, 2,751개 성분, 59,598개 관계 매핑 DB 구축 및 무결성 검증 완료.
- Vercel + Supabase PostgreSQL (서울 리전) 배포 및 안정적 동작 확인.
- 340개 자동화 테스트 중 339개 통과 (1개 PostgreSQL 통합 테스트는 로컬 스킵).
- EVE 챗봇은 프론트엔드 모의 위젯(Mock)으로 작동하며 3종 대표 질문 칩을 제공함.

### 미확정 및 주의 사항 (Limitations)
- 트랙 B 원료적 효능 태그의 UI 전면 노출은 현재 '준비 중' 상태임.
- EVE 챗봇은 런타임 Gemini API 실시간 백엔드 스트리밍 통신이 연결된 상태가 아님 (향후 로드맵 과제).

---

## 7. 발표자료 활용 포인트

```
[슬라이드 구성 추천]
1. MVP 핵심 가치: "주관적 평점이 아닌, 식약처 고시 기반 팩트 체크"
2. 기능 완성도 지표: Must 10개 중 9개 완벽 구현(1개 부분 완료), Should 7개 중 5개 구현
3. 기술적 차별점:
   - In-place Upgrade (비회원 데이터 100% 보존)
   - 오일류 4분할 분석 (마케팅 허상 극복)
   - 340개 자동화 테스트 스위트를 통한 견고한 엔지니어링 품질
```

---

## 8. 최종 요약

Beauty Archive MVP는 초기 기획된 **화장대 루틴 등록 $\rightarrow$ 3대 기능성 중복 감지 $\rightarrow$ 제품 교체 시뮬레이션 $\rightarrow$ 3종 제품 간 성분 비교**의 핵심 여정을 결함 없이 완성하였다. 법적 리스크 방지(개인정보 직접 동의, 비의료 고지)와 데이터 신뢰도(식약처 100% 대조)를 확보함으로써, 심사위원에게 **"기획의 완성도와 엔지니어링의 신뢰성을 모두 증명한 실용적 프로덕트"**로 제시할 수 있다.
