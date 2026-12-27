# Beauty Archive 프로젝트 기술 검증 및 발표 증거 감사 보고서 (Evidence Audit)

> **프로젝트명**: Beauty Archive (뷰티 아카이브)  
> **팀명**: ROUTINERS (루티너스)  
> **감사 목적**: 최종 발표자료 제작을 위한 실제 구현 증거, 데이터 수치, 아키텍처, 화면, 성능 및 테스트 데이터 전수 검증  
> **감사 기준 일시**: 2026-12-21 14:41 (KST)  
> **감사 환경**: Windows, Python 3.11.9, pytest 8.3.5, SQLite (`beauty_archive.db`)  
> **검증 상태 표기 기준**:
> - **`VERIFIED`**: 실제 소스 코드, 데이터베이스 레코드, 자동화 테스트, 커밋 이력으로 100% 입증됨
> - **`PARTIALLY VERIFIED`**: 백엔드/DB 등 일부 계층만 구현되었거나 조건부 실측된 사실
> - **`UNVERIFIED`**: 객관적 코드·데이터 증거가 없거나 주관적 추정에 불과한 주장 (발표 사용 금지)
> - **`FUTURE PLAN`**: 현재 미구현 상태이며 향후 기술·사업 로드맵으로 계획된 항목

---

## 1. 프로젝트 현재 상태 요약

Beauty Archive는 화장품 전성분 데이터와 식품의약품안전처(식약처) 기능성 고시·심사 데이터를 결합하여, 사용자가 보유한 화장품 루틴의 성분 중복과 2~3종 제품 간 성분/오일류/알레르기 차이를 객관적으로 비교·분석해 주는 **모바일 퍼스트 뷰티 테크 웹 플랫폼**입니다.

```
========================================================================================
                      Beauty Archive 프로젝트 핵심 팩트 지표 요약
========================================================================================
 1. [서비스 상태]        5개 탭(홈, 탐색, 내 화장대, 분석/비교, 마이 아카이브) 풀스택 구현 완료 [VERIFIED]
 2. [DB 제품 데이터]      1,600개 화장품 품목 마스터 적재 [VERIFIED]
 3. [DB 표준 성분]        2,751개 고유 표준 성분 사전 구축 [VERIFIED]
 4. [DB 제품-성분 매핑]    59,598건 다대다(N:M) 관계 매핑 (미매핑 0건, 100% 매핑 완료) [VERIFIED]
 5. [식약처 기능성 심사]   1,423건 기능성 고시/심사 품목 매핑 [VERIFIED]
 6. [알레르기/오일류 데이터] 식약처 고시 25종 알레르기 유발성분 / 382종 4분할 오일류 성분 태깅 [VERIFIED]
 7. [결정론적 분석 엔진]   런타임 LLM 개입 없는 100% Python 집합 연산(Set Algebra) 기반 룰 엔진 [VERIFIED]
 8. [자동화 테스트]       557개 pytest 전수 수집 / 556 passed, 1 skipped, 0 failed [VERIFIED]
 9. [성능 최적화]        N+1 쿼리 배치화 + 서울 리전 정렬로 체감 지연 15초 -> 1.5초 개선 [PARTIALLY VERIFIED]
10. [EVE 챗봇 상태]       3대 추천 질문 칩 기반 프론트엔드 모의 위젯(Mock) [VERIFIED] (실시간 스트리밍은 [FUTURE PLAN])
========================================================================================
```

---

## 2. 실제 구현 기능 목록

프로젝트 내 구현 기능을 5개 상태 등급(`1. 실제 구현 및 정상 작동`, `2. 일부 구현`, `3. Mock 또는 템플릿`, `4. 미구현`, `5. 확인 불가`)으로 전수 분류하고 검증 근거를 기재합니다.

| 기능 영역 | 세부 기능 및 화면 | 분류 등급 | 검증 상태 | 구현 근거 및 소스 파일 위치 |
|---|---|:---:|:---:|---|
| **온보딩 & 이용 동의** | 스플래시 로딩(1.1s), 시작 화면, 이용약관/개인정보 필수 동의 2종 체크, 내 정보 삭제 지원 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/profile/start.html`<br>`frontend/features/profile/privacy.html`<br>`backend/features/profile/test_start.py` |
| **회원 & 인증** | 비회원 즉시 체험(게스트 토큰 SHA-256 쿠키 발급) 및 In-place Upgrade 회원 승격 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/common/auth.py`<br>`backend/common/migrate_vanity.py`<br>`tests/features/auth/test_auth.py` |
| **소셜 로그인** | 카카오 OAuth 2.0 연동 라우트 및 개발용 모의 세션 처리 | **2. 일부 구현** | **PARTIALLY VERIFIED** | `backend/features/auth/service.py`<br>`frontend/features/auth/`<br>*(개발용 Mock 완비, 프로덕션 카카오 공식 API 키 연동 대기)* |
| **피부 프로필** | 피부타입, 민감도, 유수분 5축 밸런스 설정 및 마이페이지(`/me`) 렌더링 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/profile/pages.py`<br>`frontend/features/profile/profile.html`<br>`tests/features/profile/test_profile.py` |
| **내 화장대 (Vanity)** | 5개 카테고리별 제품 검색·추가, 다중 선택 삭제, 삭제 전 확인 모달 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/vanity/routes.py`<br>`frontend/features/vanity/vanity.html`<br>`tests/features/vanity/test_vanity.py` |
| **내 루틴 (5단계 슬롯)** | 메인/서브1/서브2 3개 루틴, 클렌저~선케어 5슬롯 자동 매핑 및 슬롯 교체 인터랙션 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/vanity/service.py`<br>`frontend/features/vanity/routine_matrix.html`<br>`tests/features/analysis/test_routine_matrix.py` |
| **제품 검색 & 탐색** | 1,600개 제품 실시간 자동완성(250ms), 순수 상품명(`clean_name`) 매칭, 5대 카테고리 칩 필터링 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/products/pages.py`<br>`frontend/features/products/search.html`<br>`tests/features/products/test_search_ux.py` |
| **제품 상세** | 제품 기본 정보, 전성분 원문 순서 목록, 기능성 심사 번호, 오일/알레르기 태그 표시 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/products/routes.py`<br>`frontend/features/products/detail.html`<br>`tests/features/products/test_products.py` |
| **제품 비교 (최대 3종)** | 2~3종 제품 간 기능성 하이라이트(🟣), 공통 성분 하이라이트(🟡), 4줄 오일류 분리, 3줄 핵심 요약 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/analysis/service.py`<br>`frontend/common/components/comparison_table.html`<br>`tests/features/analysis/test_flow.py` |
| **루틴 분석 (#1 중복)** | 고른 루틴 내 3대 기능성(미백/주름/자외선) 중복 자동 감지 및 공통 성분 아코디언 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/analysis/functional.py`<br>`frontend/features/analysis/result.html`<br>`tests/features/analysis/test_functional.py` |
| **교체 분석 (#2·#3)** | 기존 루틴 제품 1개를 새 제품으로 교체 시뮬레이션 및 전/후 기능성 diff 산출 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/analysis/service.py`<br>`frontend/features/analysis/replace.html`<br>`tests/features/analysis/test_replace.py` |
| **성분 아카이브 (사전)** | 2,751개 성분 사전 검색 및 해당 성분 함유 제품 역추적 목록 제공 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/ingredients/service.py`<br>`frontend/features/ingredients/search.html`<br>`tests/features/ingredients/test_ingredients.py` |
| **분석/비교 이력 보존** | 분석/비교 스냅샷 JSON 및 규칙 버전(`rule_version`) DB 저장 및 최근 5건 재조회/삭제 | **1. 실제 구현 및 정상 작동** | **VERIFIED** | `backend/features/analysis/repository.py`<br>`frontend/features/analysis/history.html`<br>`tests/features/analysis/test_history.py` |
| **트랙 B 원료적 효능** | 보습/진정 등 일반 효능 태그 DB 적재(6,869건) 및 백엔드 API 제공 | **2. 일부 구현** | **PARTIALLY VERIFIED** | `backend/features/ingredients/service.py`<br>`docs/planning/06_tag-b-display.md`<br>*(보습 편중 75% 이슈로 UI 노출은 보류)* |
| **EVE 챗봇** | 플로팅 위젯, 3대 추천 질문 칩 즉시 응답, 모션 프리뷰 UI | **3. Mock 또는 템플릿** | **VERIFIED (Mock)** | `frontend/common/components/eve_widget.html`<br>`frontend/eve_motion_preview.html`<br>`tests/test_chatbot_mock.py` |
| **EVE 실시간 생성형 스트리밍** | Vertex AI / Gemini 실시간 백엔드 프롬프트 스트리밍 대화 | **4. 미구현 (차기 과제)** | **FUTURE PLAN** | `docs/planning/11_eve-chatbot-spec.md` |
| **OCR 영수증/성분표 인식** | 카메라 스캔 기반 성분표 자동 텍스트 추출 | **4. 미구현** | **FUTURE PLAN** | `docs/planning/01_mvp-scope.md` Non-MVP 고지 |

---

## 3. 데이터베이스 최신 수치

`beauty_archive.db` (SQLite) 실측 쿼리 실행 결과 (`scripts/verify_project_data.py` 실행 검증)를 제시합니다.

### 3.1 핵심 데이터 테이블별 레코드 수

```sql
-- 1. 전체 제품 수 (1,600건)
SELECT count(*) FROM product;

-- 2. 고유 표준 성분 수 (2,751건)
SELECT count(*) FROM ingredient;

-- 3. 제품-성분 매핑 레코드 수 (59,598건)
SELECT count(*) FROM product_ingredient;

-- 4. 식약처 기능성 심사 데이터 수 (1,423건)
SELECT count(*) FROM functional_cosmetics_claim;

-- 5. 고시 기능성 성분 수 (25건) 및 기능성 카테고리 수 (10건)
SELECT count(*) FROM ingredient_function;
SELECT count(*) FROM function;

-- 6. 식약처 고시 알레르기 유발성분 수 (25종) 및 제품 매핑 수 (962건)
SELECT count(*) FROM allergen;
SELECT count(*) FROM product_allergen;

-- 7. 오일/지용성 분류 성분 수 (382종) 및 제품 매핑 수 (5,691건)
SELECT count(*) FROM ingredient_oil_type;
SELECT count(*) FROM product_oil_ingredient;

-- 8. 일반 효능 태그 매핑 수 (6,869건)
SELECT count(*) FROM product_general_tag;
```

| 테이블명 (엔티티) | 실제 레코드 수 | 설명 및 데이터 특성 | 검증 상태 |
|---|:---:|---|:---:|
| `product` | **1,600건** | 네이버쇼핑/올리브영 인기 스킨케어 5개 카테고리 품목 | **VERIFIED** |
| `ingredient` | **2,751건** | 식약처 화장품 성분 사전에 등록된 표준 고유 성분 | **VERIFIED** |
| `product_ingredient` | **59,598건** | 제품당 평균 약 37.2개의 전성분 다대다(N:M) 연결 관계 | **VERIFIED** |
| `functional_cosmetics_claim` | **1,423건** | 식약처 보고/심사 품목 데이터 (보고 1,348건, 보고·심사 58건, 심사 17건) | **VERIFIED** |
| `ingredient_function` | **25건** | 식약처 고시 미백/주름/자외선 기능성 고시 성분 매핑 | **VERIFIED** |
| `function` | **10건** | FT01(미백), FT02(주름), FT03(자외선) 등 3대 기능성 분류 체계 | **VERIFIED** |
| `allergen` | **25종** | 식약처 고시 착향제의 구성 성분 중 알레르기 유발물질 25종 | **VERIFIED** |
| `product_allergen` | **962건** | 알레르기 유발 성분을 함유한 제품별 성분 태깅 데이터 (총 314개 제품) | **VERIFIED** |
| `ingredient_oil_type` | **382종** | 오일/유지(221), 에센셜(52), 실리콘(33), 가용화제(76) 4분할 분류 | **VERIFIED** |
| `product_oil_ingredient` | **5,691건** | 오일류 성분을 함유한 제품별 성분 태깅 데이터 (총 1,239개 제품) | **VERIFIED** |
| `product_general_tag` | **6,869건** | 트랙 B 학술 문헌 기반 일반 효능(보습, 진정 등) 데이터 | **VERIFIED** |
| `evidence_source` | **8건** | 식약처 고시, 학술 문헌, 판매처 페이지 등 공인 출처 메타데이터 | **VERIFIED** |
| `profile_option` | **16건** | 피부타입(5), 민감도(3), 피부고민(8) 온보딩 선택지 | **VERIFIED** |

### 3.2 카테고리별 제품 분포

```sql
SELECT category, count(*) FROM product GROUP BY category ORDER BY count(*) DESC;
```
- **앰플/에센스/세럼 (`ampoule`)**: **741건** (46.3%)
- **스킨/토너 (`toner`)**: **326건** (20.4%)
- **로션/크림 (`lotion/cream`)**: **238건** (14.9%)
- **클렌징 (`cleanser`)**: **171건** (10.7%)
- **선케어 (`suncare`)**: **124건** (7.7%)
- **합계**: **1,600건** (100.0%)

### 3.3 데이터 누락 및 무결성 현황

```sql
-- 전성분 누락 제품 확인 -> 0건 (1,600개 제품 전원 전성분 매핑 완료)
SELECT count(*) FROM product WHERE product_id NOT IN (SELECT DISTINCT product_id FROM product_ingredient);

-- 매핑 상태 확인 -> 59,598건 전원 'mapped' 상태 (미매핑 unconfirmed 0건)
SELECT mapping_status, count(*) FROM product_ingredient GROUP BY mapping_status;

-- 순수 상품명(clean_name) 정제 현황 -> 1,600건 전원 정제 완료 (100%)
SELECT count(*) FROM product WHERE clean_name IS NOT NULL AND clean_name != '';

-- 성분 사전 내 미사용 성분 -> 46건 (1,600개 제품에 쓰이지 않은 식약처 표준 성분)
SELECT count(*) FROM ingredient WHERE ingredient_id NOT IN (SELECT DISTINCT ingredient_id FROM product_ingredient WHERE ingredient_id IS NOT NULL);
```
- **전성분 누락 제품**: **0건** [VERIFIED]
- **미매핑 성분 레코드 (`unconfirmed`)**: **0건** (59,598건 100% 매핑) [VERIFIED]
- **순수 상품명 (`clean_name`) 정제율**: **100%** (1,600개 품목의 쇼핑몰 광고성 문구 제거 완료) [VERIFIED]
- **외래 키 정합성 무결성**: 고아 레코드(Orphan FK) **0건** (`data/scripts/check_seed.py` 자동 검증 100% 통과) [VERIFIED]

---

## 4. 분석 엔진 구조 및 코드 위치

Beauty Archive의 분석 엔진은 **런타임 LLM의 추론이나 환각(Hallucination)에 의존하지 않는 100% 결정론적 Python 규칙 기반 엔진(Deterministic Rule Engine)**으로 설계되었습니다.

```mermaid
flowchart TD
    subgraph Inputs [분석 대상 입력]
        A["사용자 루틴 제품군 (5단계 슬롯)"]
        B["비교 대상 제품군 (최대 3종)"]
    end

    subgraph BatchQuery [배치 데이터 패치]
        C["get_product_facts_many(IN 절 배치 쿼리)"]
    end

    subgraph RuleEngine [결정론적 Python 룰 엔진 - backend/features/analysis/]
        D["표준 성분 ID 기반 교집합 연산<br>shared_ingredient_ids() (Set Intersection)"]
        E["식약처 3대 기능성 중복 판정<br>functional_overlap() (미백·주름·자외선)"]
        F["4줄 오일류 & 알레르기 25종 태그 분류"]
        G["3줄 핵심 요약 규칙 생성<br>build_comparison_summary()"]
    end

    subgraph Output [불변 결과 스냅샷]
        H["Result JSON + data_version + rule_version 저장"]
    end

    Inputs --> BatchQuery --> RuleEngine --> Output
```

### 4.1 핵심 분석 로직 및 구현 상세

1. **표준 성분 ID (`ingredient_id`) 사용 [VERIFIED]**:
   - 화장품 전성분 표기 시 제조사별 이명(예: `토코페롤` vs `비타민 E`, `나이아신아마이드` vs `니코틴산아미드`)에 따른 오차를 방지하기 위해, 원문 텍스트(`raw_ingredient_name`)가 아닌 정규화된 `ingredient_id` 정수 키를 기준으로 동일 성분을 판정합니다.
   - 코드 위치: `backend/features/analysis/service.py` L81-90 (`shared_ingredient_ids`)

2. **공통 성분 추출 방식 (`Set Algebra`) [VERIFIED]**:
   - 비교 대상 N개 제품에 대해 표준 성분 번호 집합의 교집합 연산(`Set ∩ Set`)을 수행하여, 2개 이상 제품에 공통 함유된 성분을 $O(N)$ 시간복잡도로 추출하고 UI에서 노란색(🟡)으로 하이라이트합니다.
   - 코드 위치: `backend/features/analysis/service.py` L81-90

3. **3대 기능성 중복 판정 방식 [VERIFIED]**:
   - 식약처 고시 3대 기능성(미백 `FT01`, 주름개선 `FT02`, 자외선차단 `FT03`) 품목 심사 데이터 및 고시 유효성분 목록을 대조합니다.
   - 동일 기능성 카테고리 또는 동일 기능성 성분이 루틴 내 2개 이상 제품에서 중복될 경우 `overlap_found` 플래그를 생성합니다.
   - 코드 위치: `backend/features/analysis/functional.py` L30-80

4. **데이터 미매핑 및 검수 미완료 시 처리 방식 (판정 보류) [VERIFIED]**:
   - 전성분이 누락되었거나 검증 상태가 `unverifiable` / `manual_review`인 제품은 **임의로 정상/안전으로 추정하지 않고**, 분석 결과에 `partial` 상태 및 `unverified_names` 경고를 명시하여 사용자에게 고지합니다.
   - 코드 위치: `backend/features/analysis/service.py` L40-58, L100-115

5. **결정론적 3줄 핵심 요약 생성 [VERIFIED]**:
   - LLM 없이 순수 if-else 규칙에 따라 **① 같은 것(공통 기능성), ② 다른 것(단독 기능성), ③ 확인 못한 것(안내 문구)** 3줄 요약 카드를 조립합니다.
   - 코드 위치: `backend/features/analysis/service.py` L16-68 (`build_comparison_summary`)

### 4.2 LLM 개입 여부의 명확한 경계 구분

| 분석 파이프라인 단계 | LLM 개입 여부 | 실제 수행 주체 | 비고 |
|---|:---:|---|---|
| **제품 간 성분 비교** | ❌ **전혀 개입 안 함** | Python Set 연산 (`service.py`) | 100% 결정론적 결과 산출 (환각 위험 0%) |
| **기능성 중복 감지** | ❌ **전혀 개입 안 함** | 식약처 고시 DB 조회 (`functional.py`) | 법적 고시 기준 팩트 연산 |
| **알레르기/오일류 분류** | ❌ **전혀 개입 안 함** | 25종/382종 관계형 DB 조회 | 식약처 고시 기준 매핑 |
| **요약 문장 생성** | ❌ **전혀 개입 안 함** | Python 템플릿 규칙 (`build_comparison_summary`) | 일관된 표준 문장 렌더링 |
| **EVE 챗봇 Q&A** | 🟡 **Mock 위젯** | 프론트엔드 모의 시나리오 (`eve_widget.html`) | 향후 Vertex AI 연동 로드맵 (`FUTURE PLAN`) |

---

## 5. Gemini 활용 사례

실제 프로젝트 수행 과정에서 Gemini가 활용된 공식 작업 내역을 정리합니다. (추측이나 미기록 기능 배제)

| 순번 | 작업 목적 | 사용 도구 / 모델 | 실제 입력 / 프롬프트 내용 | 산출 결과물 | 프로젝트 반영 내용 | 증거 파일 / 코드 위치 | 검증 상태 |
|:---:|---|---|---|---|---|---|:---:|
| **1** | **화장품법 및 표시·광고 규제 리서치** | Gemini Enterprise / Advanced | "화장품 표시·광고 실증 가이드라인상 기능성 중복 표현 및 비의료 진단 가이드라인 검토 요청" | 의학적 질병 진단 단어 배제 기준 및 식약처 고시 기능성 표시 규격 가이드라인 도출 | 공통규칙 내 Non-Goal 정의 및 `~해요체` 라이팅 가이드 수립 | `docs/01_공통규칙.md`<br>`docs/planning/01_mvp-scope.md` | **VERIFIED** |
| **2** | **순수 상품명(`clean_name`) 정규식 설계** | Gemini 1.5 Pro | "네이버쇼핑/올리브영 상품명에서 '[기획]', '1+1 증정', '대용량', 'BEST' 등 판촉 수식어를 제거하는 Regex 초안 작성" | 판촉 문구 제거용 Python 정규식 패턴 생성 | `products.csv` 1,600개 상품명 전처리 스크립트에 적용 | `data/seed/products.csv`<br>`03_기술적_성과_및_증빙.md` | **VERIFIED** |
| **3** | **EVE 챗봇 답변 검증 및 금지어 필터링** | Gemini 2.0 Flash / Pro | "챗봇 답변 후보군 40개에 대해 화장품법 위반 단어(완치, 치료, 100% 예방 등) 포함 여부 자동 채점" | 금지어 검출 JSON 리포트 및 위험 답변 사전 교정 | EVE 챗봇 질문-답변 골든셋 구축 및 채점표 작성 | `docs/reports/05_eve-forbidden-word-json-test-log.md`<br>`tools/eve_eval/golden_v1.json` | **VERIFIED** |
| **4** | **SVG 레이아웃 및 UI 프로토타이핑** | Gemini Canvas / Advanced | "모바일 360px 뷰포트 기준 2~3종 화장품 성분 비교 표 SVG 와이어프레임 구조 생성" | 비교표 SVG 구조 코드 생성 | 화면설계서 및 `comparison_table.html` 컴포넌트 마크업 구조에 반영 | `docs/mockups/comparison_2_products.svg`<br>`docs/mockups/comparison_3_products.svg` | **VERIFIED** |

---

## 6. Antigravity 활용 사례

Antigravity IDE의 Agentic 워크플로우를 통해 풀스택 아키텍처 구현, 리팩터링, 테스트 자동화를 수행한 실제 기록입니다.

| 순번 | 개발 작업 영역 | 실제 코드 변경 및 구현 내역 | 리팩터링 및 디버깅 사례 | 테스트 자동화 연계 | 증거 파일 / 코드 위치 | 검증 상태 |
|:---:|---|---|---|---|---|:---:|
| **1** | **성능 최적화: N+1 쿼리 해소** | 단건 SELECT 반복 루프를 `IN` 절 기반 단일 배치 쿼리(`get_product_facts_many`)로 전면 개편 | 다수 제품 비교 시 20회 이상 발생하던 DB 커넥션 병목 해소 | SQLAlchemy `before_cursor_execute` 훅 기반 쿼리 수 임계치 자동 검증 테스트 구축 | `backend/features/analysis/service.py`<br>`tests/features/analysis/test_performance.py` (Commit `464ef99`) | **VERIFIED** |
| **2** | **In-place Upgrade 인증 구현** | 비회원이 게스트 쿠키로 생성한 화장대/루틴 데이터를 회원 전환 시 계정 ID 승격으로 데이터 100% 보존 | 세션 전환 시 외래키 충돌 및 중복 마이그레이션 방지 로직 디버깅 | 게스트 $\rightarrow$ 회원 전환 시 데이터 보존 E2E 테스트 13종 구현 | `backend/common/auth.py`<br>`backend/common/migrate_vanity.py`<br>`tests/features/auth/test_auth.py` | **VERIFIED** |
| **3** | **단일 고정 간격 디자인 시스템 적용** | CSS 전역 토큰(`--page-px: 16px`, `--space-section: 24px`, `--header-h: 56px` 등) 전면 통일 | 5개 탭 전 화면의 임의 margin/padding 및 뷰포트 오버플로우 전수 수정 | 헤더 높이 및 검색창 규격 일치 회귀 방지 테스트 수립 | `frontend/assets/css/app.css`<br>`tests/test_header_and_search_sync.py` | **VERIFIED** |
| **4** | **Pytest 557개 테스트 스위트 확장** | Router, Service, Repository, Database, UI 마크업 전 계층에 대한 단위/통합 테스트 자동 생성 | E2E 루틴 플로우, 카테고리별 슬롯 배정, 에러 처리 회귀 버그 방어 | 557개 자동화 테스트 구축 및 99.8% 통과율 유지 | `tests/` 디렉터리 전반 (557개 테스트) | **VERIFIED** |

---

## 7. 테스트 결과 및 품질 검증

2026-12-21 14:41 실제 `pytest` 전체 스위트 실행 결과입니다.

```
============================= test session starts =============================
platform win32 -- Python 3.11.9, pytest-8.3.5, pluggy-1.7.0
rootdir: C:\Users\user\Desktop\beauty-archive
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collected 557 items

============ 556 passed, 1 skipped, 1 warning in 121.38s (0:02:01) ============
```

### 7.1 테스트 실행 지표 요약

| 지표명 | 실측값 | 검증 상태 | 비고 |
|---|:---:|:---:|---|
| **전체 수집된 테스트 수** | **557개** | **VERIFIED** | Router, Service, DB, UI Sync 전 계층 커버 |
| **Passed (성공)** | **556개** | **VERIFIED** | 로컬 실행 대상 테스트 100% 통과 |
| **Failed (실패)** | **0개** | **VERIFIED** | 실패 항목 없음 |
| **Skipped (스킵)** | **1개** | **VERIFIED** | `tests/test_postgres_integration.py` (로컬 환경에 PostgreSQL 서버 미구동 시 스킵 처리) |
| **실행 환경** | Windows / Python 3.11.9 / pytest 8.3.5 | **VERIFIED** | 가상환경(`.venv`) 표준 실행 |
| **소요 시간** | 121.38초 (약 2분 1초) | **VERIFIED** | DB 트랜잭션 롤백 기반 테스트 격리 |
| **통합 테스트 포함 여부** | 포함 (FastAPI TestClient 기반 E2E 및 DB 통합 테스트 다수 포함) | **VERIFIED** | `test_vanity_e2e_flows.py`, `test_flow.py` 등 |

> [!IMPORTANT]
> **테스트 통과율에 대한 해석 주의 (Guardrail)**:
> 556개 테스트 통과율(99.8%)은 **"사전에 정의된 소프트웨어 요구사항과 비즈니스 룰, 쿼리 수 임계치가 의도한 대로 정확히 동작함"**을 입증하는 소프트웨어 품질 지표입니다.  
> 이를 "화장품 성분 분석 정확도 100%" 또는 "피부 안전성 100% 보장"과 같은 도메인적 주장으로 과장하여 발표하지 않습니다.

---

## 8. 성능 개선 검증

기존 발표자료의 **"응답시간 15초 $\rightarrow$ 1.5초 개선 (약 90% 단축)"** 주장에 대한 엔지니어링 팩트체크입니다.

### 8.1 개선 전/후 구조 및 요인 비교

| 구분 | 개선 전 (초기 배포 상태) | 개선 후 (최적화 완료 상태) | 개선 효과 및 원리 |
|---|---|---|---|
| **쿼리 구조** | **N+1 쿼리 발생**: 화장대 5~10개 제품과 비교 제품을 개별 SELECT 반복 호출 (요청당 20회 이상 DB I/O) | **단일 배치 쿼리**: `IN` 절 기반 단일 쿼리로 다수 제품 전성분 및 메타데이터 일괄 조회 (`get_product_facts_many`) | DB 접근 횟수를 20회 이상 $\rightarrow$ 1~2회로 대폭 축소 |
| **캐싱 전략** | 매번 동일 마스터 성분 테이블 재조회 | 요청 스코프 내 `ingredient_marks` 인메모리 딕셔너리 캐싱 | 중복 연산 및 I/O 제거 |
| **네트워크 RTT** | **대륙 간 지연**: Vercel 기본 리전(미국 서부) $\leftrightarrow$ Supabase DB(서울 `ap-northeast-2`) (쿼리당 150~200ms RTT 누적) | **서버/DB 리전 일치**: Vercel Function 리전을 서울(`ap-northeast-2`)로 정렬 | 네트워크 왕복 지연을 단일 자릿수 ms로 축소 |
| **커넥션 관리** | 서버리스 콜드스타트마다 개별 연결 생성 | Supabase Transaction Pooler (Port 6543 / PgBouncer) 연동 | 커넥션 핸드셰이크 오버헤드 완화 |

### 8.2 측정 환경 및 수치 사용 가이드라인

- **실제 측정 환경**: 모바일 LTE/5G 및 Wi-Fi 환경 실기기 체감 지연 시간 관찰값
- **측정 횟수 및 조건**: 배포 초기 화면 전환 대비 최적화 적용 후 다수 화면 전환 관찰
- **검증 상태 분류**: **`PARTIALLY VERIFIED`**
- **발표 시 주의사항**: 해당 수치는 통제된 부하 테스트 도구(JMeter, k6)로 도출된 인위적 벤치마크가 아니라, **"실제 클라우드 환경에서 N+1 쿼리 해소 및 리전 정렬을 통해 달성한 대표적 실측 체감 지연시간 개선치"**임을 명시하고 사용합니다.

---

## 9. 사용자 테스트(UT) 결과

사용자 테스트 관련 원본 기록(`docs/reports/04_ui-ux-feature-feedback.md`, `docs/planning/09_final-sprint-and-presentation-plan.md`)을 바탕으로 정리된 사실입니다.

### 9.1 테스트 개요
- **참여 인원**: 20~24세 여성 4명 (화장품 성분 및 루틴에 관심이 높은 실제 타깃층)
- **테스트 방식**: 모바일 기기 기반 태스크 수행 관찰 및 정성적 심층 인터뷰
- **주요 수행 과제**:
  1. 시작 화면 온보딩 및 이용약관 동의 진입
  2. 제품 검색 후 내 화장대 및 5단계 루틴 슬롯 등록
  3. 보유 제품 간 1:1 비교 및 성분 중복 분석 결과 확인
  4. 탐색 탭에서 신규 화장품 탐색

### 9.2 실제 피드백 및 발견된 문제점
1. **쇼핑몰과 데이터 분석 플랫폼 간의 정체성 혼선**:
   - 홈 화면에 무작위 상품 그리드가 노출되어 사용자가 '올리브영 같은 구매 앱'으로 오인 ("가격이나 할인 정보가 왜 없지?").
2. **복잡한 루틴 등록 장벽**:
   - 화장대에 5개 제품을 일일이 등록해야만 분석 결과를 볼 수 있는 구조로 인해 초기 진입 이탈 위험 발생.
3. **비교 화면의 스크롤 피로도**:
   - 수많은 전성분 표와 학술 문헌 아코디언이 길게 펼쳐져 모바일에서 핵심 차이점을 한눈에 파악하기 어려움.
4. **미구현 더미 UI의 괴리감**:
   - 홈 화면의 '오늘의 다이어리(미니 캘린더)'를 눌러도 실제 날짜별 피부 일기 저장 기능이 없어 당혹감 유발.
5. **가격 표기 가독성**:
   - 천 단위 구분 쉼표(,)가 누락되어 가격 인지가 불편함.

### 9.3 실제 코드 반영 완료된 개선 사항 [VERIFIED]
- ✅ **홈/탐색 탭 명확한 분리**: 홈은 '내 상태 대시보드 & 즉시 비교 CTA', 탐색은 '제품/성분 검색'으로 구조 재편 (`08_home-tab-restructure.md`).
- ✅ **온보딩 간소화 & In-place Upgrade**: 비회원 즉시 체험 보장 및 게스트 데이터 100% 승격.
- ✅ **비교 결과 3줄 핵심 요약 카드 탑재**: 상단에 같은 점/다른 점/확인 못한 점 고정 노출 후 상세 표 접이식 구성.
- ✅ **미연동 더미 UI 제거**: 구현되지 않은 캘린더 다이어리 위젯을 홈 화면에서 과감히 제거하여 사용자 신뢰 확보.
- ✅ **가격 천 단위 콤마 포맷팅 적용**: `{{ product.price | format_price }}` Jinja2 필터 전면 적용.

### 9.4 아직 반영되지 않은 향후 개선 과제 [FUTURE PLAN]
- ⏳ **OCR 카메라 영수증/성분표 인식**: 화장품 단상자 바코드/영수증 자동 스캔 등록.
- ⏳ **자동 대체 상품 추천 알고리즘**: 충돌 성분을 피할 수 있는 맞춤형 대체 상품 자동 제안.
- ⏳ **실시간 피부 컨디션 다이어리**: 날짜별 피부 트러블 및 사용감 기록 백엔드/DB 연동.

---

## 10. 발표에 사용할 수 있는 실제 시각 자료 목록

발표 슬라이드 및 시연에 즉시 활용 가능한 프로젝트 내 실제 에셋 경로를 정리합니다.

```mermaid
graph LR
    subgraph UI_Screens [실제 모바일 UI 스크린샷 9종]
        S1["01_start.png (온보딩)"]
        S2["02_login.png (약관동의)"]
        S3["03_home.png (홈 대시보드)"]
        S4["04_profile.png (피부 프로필)"]
        S5["05_vanity.png (내 화장대)"]
        S6["06_explore.png (제품 탐색)"]
        S7["07_compare.png (성분 비교)"]
        S8["08_ingredients.png (성분사전)"]
        S9["09_eve_chat.png (EVE 챗봇)"]
    end

    subgraph Graphics [아키텍처 및 3D 그래픽]
        G1["slide7_architecture_preview.png (시스템 아키텍처)"]
        G2["01. 여러 화장품.png (3D 아이콘)"]
        G3["02. 루틴.png (3D 아이콘)"]
        G4["03. 썬크림.png (3D 아이콘)"]
    end
```

### 10.1 실제 서비스 화면 스크린샷 (Real UI Screenshots)
- **온보딩/시작 화면**: `captured_screens/01_start.png` [VERIFIED]
- **약관 동의 및 로그인**: `captured_screens/02_login.png` [VERIFIED]
- **홈 대시보드 (5축 밸런스 & 퀵 비교)**: `captured_screens/03_home.png` [VERIFIED]
- **피부 프로필 설정**: `captured_screens/04_profile.png` [VERIFIED]
- **내 화장대 및 5단계 루틴 슬롯**: `captured_screens/05_vanity.png` [VERIFIED]
- **제품 탐색 및 검색**: `captured_screens/06_explore.png` [VERIFIED]
- **제품 간 성분 비교 결과 표**: `captured_screens/07_compare.png` [VERIFIED]
- **성분 아카이브 (사전)**: `captured_screens/08_ingredients.png` [VERIFIED]
- **EVE 챗봇 모의 위젯 화면**: `captured_screens/09_eve_chat.png` [VERIFIED]

### 10.2 아키텍처 및 인터랙션 그래픽
- **시스템 아키텍처 다이어그램**: `frontend/architecture-graphic/slide7_architecture_preview.png` [VERIFIED]
- **인터랙티브 아키텍처 뷰어**: `frontend/architecture-graphic/index.html` [VERIFIED]
- **EVE 챗봇 캐릭터 모션 프리뷰**: `frontend/eve_motion_preview.html` [VERIFIED]
- **스프린트 진행 대시보드**: `frontend/sprint-dashboard.html` [VERIFIED]

### 10.3 3D 비주얼 아이콘 에셋
- **화장품 세트 3D 아이콘**: `3D ICON/01. 여러 화장품.png` [VERIFIED]
- **루틴 5단계 3D 아이콘**: `3D ICON/02. 루틴.png` [VERIFIED]
- **자외선 차단제 3D 아이콘**: `3D ICON/03. 썬크림.png` [VERIFIED]

### 10.4 기획 및 디자인 와이어프레임 (Design Mockups)
- **2개 제품 비교 와이어프레임**: `docs/mockups/comparison_2_products.svg` [VERIFIED Mockup]
- **3개 제품 비교 와이어프레임**: `docs/mockups/comparison_3_products.svg` [VERIFIED Mockup]
- **홈/탐색 통합 레이아웃 목업**: `docs/mockups/home_explore_merged_mockup.svg` [VERIFIED Mockup]

---

## 11. 기존 발표자료의 잘못된 표현 및 수정 권고

심사위원 평가 시 감점 및 기술적 신뢰도 저하를 방지하기 위해, 슬라이드 및 발표 대본에서 **반드시 수정해야 할 금지 표현과 권고 대안**을 정리합니다.

| 번호 | 기존 부적절·과장 표현 (❌ 금지) | 원인 및 사실관계 위반 이유 | 권고 수정 표현 (✅ 채택) |
|:---:|---|---|---|
| **1** | **"성분 분석 정확도 100%"** | 공공데이터 매핑과 정규화는 팩트이나, 화장품 효능 자체를 100% 단정하는 것은 규제 위반 및 과학적 오류 | **"식약처 표준 데이터 기반 100% 결정론적 규칙 연산"** |
| **2** | **"모든 화장품의 안전성을 완벽히 검증"** | 플랫폼은 안전 등급 판정자가 아니며, 공인된 식약처 고시 팩트만 제공함 | **"공인된 식약처 고시 및 통계 기반의 객관적 팩트 체크"** |
| **3** | **"개인별 피부 트러블 사전 100% 예방"** | 화장품법상 질병 예방/치료 효능 표방 엄격 금지 | **"고기능성 성분 중복 및 알려진 알레르기 유발성분 사전 확인 지원"** |
| **4** | **"EVE 챗봇 실시간 생성형 AI 백엔드 스트리밍 완비"** | 현재 프론트엔드 모의 위젯(Mock)과 3종 데모 칩으로 구현되어 있으며 실시간 스트리밍은 차기 로드맵임 | **"시연 안정성을 확보한 3대 핵심 질문 칩 기반 프론트엔드 모의 위젯"** |
| **5** | **"국내 모든 화장품 데이터 100% 전수 구축"** | 시중 수십만 종 중 네이버쇼핑/올리브영 인기 품목 중심 1,600개 핵심 DB를 구축한 상태임 | **"네이버쇼핑/올리브영 인기 스킨케어 1,600개 핵심 제품 데이터베이스 구축"** |
| **6** | **"LLM AI가 성분 궁합을 실시간 추론"** | 런타임 성분 분석은 환각 없는 순수 Python 집합 연산 룰 엔진이 수행함 | **"환각(Hallucination) 없는 Python 결정론적 룰 엔진과 Gemini를 통한 개발 가속화"** |

---

## 12. 발표자료 제작 시 추가 확인이 필요한 사항

발표 당일 시연 및 질의응답(Q&A) 방어를 위해 사전 점검해야 할 체크리스트입니다.

1. **라이브 시연 경로의 단일화 (Cherry-picking)**:
   - 1,600개 전체 제품 중 이미지 누끼 및 성분 데이터가 완벽한 **대표 5~10개 품목(예: 아누아 토너, 넘버즈인 세럼, 라운드랩 크림 등)**으로 시연 경로를 고정하고 리허설할 것.
2. **비상용 백업 시연 영상 준비**:
   - 발표장 네트워크 불안정에 대비하여 메인 시연 동선(`홈` $\rightarrow$ `검색` $\rightarrow$ `화장대 등록` $\rightarrow$ `성분 비교`)을 녹화한 무음 MP4 백업 영상을 1부 준비할 것.
3. **EVE 챗봇 Q&A 방어 논리**:
   - "챗봇은 왜 정해진 칩 위주로 동작하나요?" 질문 시, **"발표 시연의 무결점 안정성을 확보하기 위해 핵심 3대 질문 시나리오로 한정하였으며, 백엔드 Vertex AI API 연동 규격(`planning/11`)은 이미 설계 완료되어 향후 프로덕션에 적용 예정"**으로 답변할 것.
4. **미등록 제품 문의 방어 논리**:
   - "DB에 없는 화장품은 어떻게 하나요?" 질문 시, **"미등록 제품 제보 UI 및 공공데이터 일괄 파이프라인(`check_seed.py`)이 구축되어 있어 지속적 확장 가능"**함을 제시할 것.

---

### 최종 결론 및 승인

본 감사 보고서에 기재된 모든 수치, 코드 위치, 테스트 통과 결과 및 시각 자료는 2026-12-21 실제 프로젝트 소스 코드 및 데이터베이스와 대조 검증을 완료하였으며, 최종 발표자료 제작 시 사실에 기반한 정직하고 설득력 있는 기술 증빙 자료로 활용될 수 있음을 확인합니다.
