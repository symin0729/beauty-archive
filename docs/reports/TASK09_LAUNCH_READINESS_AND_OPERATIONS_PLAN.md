# TASK 09. 서비스 출시 및 운영 전환 계획서 (Launch Readiness & Operations Plan)

> **문서 버전**: v1.0  
> **작성일자**: 2026-12-19  
> **작성 기준**: TASK 08.4 최종 QA 보고서, 최신 승인 PRD v1.7, 공통규칙 v2.0, 배포 가이드 v1.0  
> **프로젝트 현재 판정**: **CONDITIONAL READY (조건부 출시 준비 완료)**  
> **책임자**: H (Frontend QA), J (Data Lead), M (Backend & Infra Lead), PM (Total Project Lead)

---

## 1. Executive Summary

본 문서는 Beauty Archive MVP의 개발 및 종합 품질 감사(TASK 08.1~TASK 08.4) 결과를 바탕으로, 실제 프로덕션 서비스 출시를 위한 **운영 전환(Operations Transition) 계획 및 릴리즈 실행 절차**를 수립한 보고서예요.

현재 Beauty Archive MVP는 로컬 및 테스트 환경에서 **Must 핵심 기능(M1~M11) 100% 구현, 1,600개 제품 및 59,598개 성분 매핑의 무결성 입증, 탈퇴 시 개인정보 완전 삭제 파이프라인 검증**을 완료하여 P0(출시 차단) 결함 0건을 확인했어요.

다만, 보안 정책상 자격 증명이 분리된 **Supabase 운영 PostgreSQL DB 적재 실측치**와 **Vercel 운영 공식 배포 도메인의 엔드투엔드(E2E) 트래픽 검증**이 완료되지 않아 현재 판정은 **`CONDITIONAL READY`**를 엄격히 유지해요. 본 계획서는 출시 전 반드시 수행해야 할 3대 기술 검증, 8대 사용자 플로우 QA, 운영 및 장애 대응 정책, 담당자별 실행 R&R을 명확히 정의하여 안전하고 결함 없는 정식 서비스를 개시하는 것을 목표로 해요.

---

## 2. 현재 MVP 출시 준비도 (Launch Readiness Baseline)

TASK 08.4 최종 QA 보고서에 기록된 검증 결과를 기준으로 하며, 실제 프로덕션 환경에서 증거가 확인되기 전까지 어떠한 항목도 임의로 `PASS`로 상향하지 않아요.

| 검증 영역 | TASK 08.4 기준 상태 | 운영 전환 계획서 판정 | 상태 정의 및 평가 근거 |
|:---|:---:|:---:|:---|
| **MVP 기능 M1~M11** | PASS | **PASS** | Must 11개 스펙 전수 구현 및 단위/통합 테스트 339개 통과 |
| **로컬 데이터 및 기능 검증** | PASS | **PASS** | 1,600개 제품, 2,751개 성분, 기능성 1,423건 100% 매핑 확인 |
| **사용자 데이터 접근 격리** | PASS | **PASS** | 게스트 SHA-256 토큰 기반 user_id 세션 물리적 격리 검증 |
| **애플리케이션 DB 삭제 처리** | PASS | **PASS** | app_user 기준 5개 자식 테이블 ON DELETE CASCADE 및 쿠키 파기 |
| **PostgreSQL 실제 통합 테스트** | UNVERIFIED | **UNVERIFIED** | `seed_postgres.py` 통과, 로컬 도커 부재로 `test_postgres_integration.py` 스킵 |
| **Supabase 운영 DB 검증** | UNVERIFIED | **UNVERIFIED** | M의 12-18 작업기록 존재하나, 대시보드 SQL Editor 원시 증거 미첨부 |
| **Vercel 실제 배포 환경 검증** | UNVERIFIED | **UNVERIFIED** | 로컬 10개 핵심 플로우 통과, 프로덕션 배포 URL 실측 로그 미첨부 |
| **최종 출시 판정** | CONDITIONAL READY | **CONDITIONAL READY** | 운영 인프라 2점(Supabase/Vercel) 실측 확인 완료 시 GO로 전환 |

### 상태 표기 범례
- **PASS**: 코드, 스키마, 테스트, 물리적 증거를 통해 검증이 완벽히 완료된 상태
- **FAIL**: 요구사항 미충족, 결함 또는 오류가 발견된 상태
- **UNVERIFIED**: 외부 권한 격리 또는 환경 부재로 물리적 확인을 대기 중인 상태
- **PENDING**: 운영 전환 실행 단계에서 담당자가 수행할 예정인 상태
- **DECISION REQUIRED**: 정책, 법적 기준, 팀 합의가 추가로 확정되어야 하는 상태

---

## 3. 출시 전 필수 검증 항목

### A. Supabase 운영 환경 검증 항목
1. **운영 DB 연결성 [PENDING]**: Vercel 서버리스 함수 및 로컬 관리자 환경에서 Session Pooler 포트(5432 / 6543)로 TLS 정상 핸드셰이크 확인.
2. **핵심 테이블 및 적재 건수 [PENDING]**: 5대 핵심 테이블의 레코드 수가 기준치와 일치하는지 전수 확인.
   - `product`: 1,600건
   - `ingredient`: 2,751건
   - `product_ingredient`: 59,598건
   - `functional_cosmetics_claim`: 1,423건
   - `ingredient_function` (Track B): 25건 (verified: 20, rejected: 5)
3. **참조 무결성 및 외래키 제약 [PENDING]**: 고아 성분 매핑 0건, 고아 클레임 0건, `ON DELETE CASCADE` 설정 확인.
4. **사용자 데이터 접근 격리 [PENDING]**: 게스트 사용자 간 데이터 조회 시 타인의 화장대/루틴 조회 불가 확인.
5. **데이터 삭제 트랜잭션 [PENDING]**: `POST /me/delete` 실행 시 `app_user` 및 연계 테이블 데이터의 영구 소멸 확인.
6. **환경변수 및 비밀정보 관리 [PASS]**: `.env`에 실서버 키 미포함, Vercel Dashboard 환경변수로 안전 격리.

### B. Vercel 운영 환경 검증 항목
1. **Production 배포 상태 [PENDING]**: 공식 도메인 접속 시 HTTP 200 정상 반환 및 SSL 인증서 유효성 확인.
2. **환경변수 주입 [PENDING]**: `DATABASE_URL`, `APP_ENV=production`, `AUTH_SECRET`, `TAXONOMY_VERSION`, `DATA_VERSION` 정상 로드.
3. **핵심 10대 화면 렌더링 [PENDING]**: 홈, 검색, 상세, 전성분, 성분상세, 비교(2/3개), 화장대, 루틴분석, 교체분석.
4. **런타임 로그 무결성 [PENDING]**: 접속 및 요청 시 Vercel Runtime Logs에 Unhandled Exception (500) 0건 유지.

### C. PostgreSQL 통합 테스트 검증 항목
1. **엔진 격차 검증 [PASS]**:
   - SQLite `AUTOINCREMENT` vs PostgreSQL `GENERATED ALWAYS AS IDENTITY`
   - `RETURNING user_id` 공통 문법 정상 동작
   - 불리언 조건 (`FALSE` vs `0`) 호환성
2. **테스트-운영 분리 [PASS]**: `schema_postgres.sql` 및 격리된 테스트 URL 구조 완비.
3. **CI 자동화 연동성 [DECISION REQUIRED]**: GitHub Actions에 PostgreSQL 서비스 컨테이너 연동 스크립트 구축 필요.

---

## 4. Supabase 운영 검증 계획

### 4.1 담당자: M (Backend / Infra) & J (Data Lead)
- **일시**: 출시 당일 D-Day 09:00~10:00
- **수행 도구**: Supabase Dashboard > SQL Editor (읽기 전용 SELECT)

### 4.2 실행 검증 쿼리 세트
M과 J는 Supabase 대시보드에서 아래 쿼리를 순서대로 실행하고 결과를 기록해요.

```sql
-- [검증 1] 핵심 마스터 테이블 적재 건수 전수 검증
SELECT 'product' AS table_name, COUNT(*) AS actual_count, 1600 AS expected_count FROM product
UNION ALL
SELECT 'ingredient', COUNT(*), 2751 FROM ingredient
UNION ALL
SELECT 'product_ingredient', COUNT(*), 59598 FROM product_ingredient
UNION ALL
SELECT 'functional_cosmetics_claim', COUNT(*), 1423 FROM functional_cosmetics_claim;

-- [검증 2] 트랙 B 일반 효능 검증 상태별 집계 (verified 20, rejected 5 확인)
SELECT verification_status, COUNT(*) AS count
FROM ingredient_function
GROUP BY verification_status;

-- [검증 3] 외래키 고아 데이터 무결성 검증 (반드시 0건이어야 함)
SELECT COUNT(*) AS orphan_mappings
FROM product_ingredient pi
LEFT JOIN product p ON pi.product_id = p.product_id
LEFT JOIN ingredient i ON pi.ingredient_id = i.ingredient_id
WHERE p.product_id IS NULL OR i.ingredient_id IS NULL;
```

### 4.3 불일치 발생 시 비상 대응 지침
- ⚠️ **시드 재적재 절대 금지**: 카운트가 다를 경우 임의로 `seed_postgres.py`를 재실행하지 않아요.
- **원인 조사 절차**: 누락된 테이블 또는 중복 행의 범위를 파악하고, J의 `data/seed/*.csv` 원본과 M의 `data/scripts/postgres_db.py` 적재 로그를 대조해요.
- **보고 체계**: J가 원인을 분석하여 PM에게 보고하고, PM의 승인 하에 트랜잭션 단위 복구를 진행해요.

---

## 5. Vercel 운영 검증 계획

### 5.1 담당자: M (Backend / Infra Lead)
- **일시**: Supabase DB 검증 완료 직후 (D-Day 10:00~11:00)
- **도구**: 브라우저 개발자 도구 (Network 탭), Vercel Dashboard Runtime Logs

### 5.2 검증 절차 및 점검표

| 번호 | 점검 대상 엔드포인트 | 기대 응답 코드 | 렌더링 검증 기준 | 로그 점검 포인트 |
|:---:|:---|:---:|:---|:---|
| 1 | `GET /` 또는 `GET /home` | 200 OK | 홈 대시보드, 검색 바, 추천 CTA 노출 | 정적 파일 404 없음 |
| 2 | `GET /explore?q=토너` | 200 OK | 토너 관련 제품 리스트 정상 페이징 | DB 검색 쿼리 지연 < 500ms |
| 3 | `GET /products/1` | 200 OK | 제품명, 브랜드, 전성분 배지, 태그 표시 | 단일 제품 조회 지연 < 200ms |
| 4 | `GET /ingredients/1` | 200 OK | 1번 정제수 상세정보, EWG 등급 표시 | 성분 사전 조회 지연 < 200ms |
| 5 | `POST /compare` (ID: 1, 2) | 303 -> 200 | 2개 제품 비교표, 공통/차이 성분 대조 | 세션 저장 정상 |
| 6 | `GET /vanity` | 200 OK | 게스트 화장대 및 메인/서브 루틴 노출 | 게스트 쿠키 발급 정상 |
| 7 | `POST /analysis/routine` | 303 -> 200 | 루틴 기능성 중복 판정 배지 4종 정상 | 분석 연산 500 오류 0건 |
| 8 | `GET /replace` | 200 OK | 제품 교체 후보 리스트 및 대조 화면 | 대체 후보 렌더링 정상 |

### 5.3 장애 발생 시 롤백 및 긴급 점검 절차
- 런타임 에러(500) 또는 DB 연결 실패(503) 발생 시, Vercel Dashboard > Deployments에서 직전 안정 배포 버전으로 **Instant Rollback**을 1분 내 실행해요.
- `APP_ENV=production`에서 상세 스택트레이스가 사용자에게 노출되지 않고 공통 오류 화면(`error.html`)이 정상 작동하는지 확인해요.

---

## 6. PostgreSQL 통합 테스트 계획

### 6.1 로컬 SQLite와 운영 PostgreSQL 엔진 차이 관리
1. **커넥션 풀링**: Vercel 서버리스 특성상 동시 연결 급증 시 DB 고갈을 막기 위해 `db_settings.py`의 `pool_size=1`, `max_overflow=0`, `prepare_threshold=None` 설정을 엄수해요.
2. **타입 호환성**: 불리언 조건에서 `0/1` 대신 `FALSE/TRUE` 명시, 대소문자 무시 검색을 위한 `ILIKE` 호환성 유지.
3. **외래키 활성화**: SQLite는 `PRAGMA foreign_keys = ON`이 필요하나, PostgreSQL은 DDL 차원에서 강제되므로 CASCADE 삭제가 완벽하게 보장돼요.

### 6.2 테스트 실행 방안
- `tests/test_postgres_integration.py`는 운영 DB를 보호하기 위해 프로덕션 연결 주소로 실행하지 않아요.
- 로컬 도커 환경(`docker run -p 5432:5432 postgres:16`) 또는 Supabase 별도 테스트용 Free 프로젝트를 `TEST_POSTGRES_URL`로 지정하여 실행해요.
- **CI 파이프라인 연동 [DECISION REQUIRED]**: GitHub Actions 워크플로우에 `services: postgres`를 추가하여 PR 머지 시 자동으로 통합 테스트가 수행되도록 구성을 권고해요.

---

## 7. 사용자 관점 통합 QA 계획 (8대 핵심 흐름)

실제 서비스 사용자 환경에서 H(프론트엔드)가 모바일 뷰포트(390×844) 및 데스크톱 뷰포트(1440×900)로 전수 점검해요.

```mermaid
flowchart TD
    F1["1. 홈 진입 (/home)"] --> F2["2. 제품 검색 (/explore)"]
    F2 --> F3["3. 제품 상세 확인 (/products/{id})"]
    F3 --> F4["4. 화장대 등록 (/vanity)"]
    F3 --> F5["5. 2개 제품 비교 (/compare)"]
    F4 --> F6["6. 루틴 분석 실행 (/analysis)"]
    F2 --> F7["7. 성분사전 조회 (/ingredients/{id})"]
    F4 --> F8["8. 내 정보 삭제 (/me/delete)"]
```

### 7.1 흐름별 QA 매트릭스

| 흐름 ID | 사용자 흐름 | 정상 동작 기준 | 테스트 데이터 | 검증 방법 및 도구 | 실패 시 대응 | 담당자 | 완료 증거 |
|:---:|:---|:---|:---|:---|:---|:---:|:---|
| **UF-01** | 서비스 접속 및 홈 진입 | 약관 동의 후 200 OK, 로고 및 검색 바 노출 | 신규 비회원 브라우저 | 모바일 크롬 시크릿 창 | 세션 쿠키 생성 확인 | H | 홈 스크린샷, 쿠키 확인 |
| **UF-02** | 제품 검색 | '진정', '토너' 입력 시 실시간 결과 리스트 노출 | 키워드 '토너', 카테고리 필터 | 검색 필터 및 키워드 조합 | 검색 인덱스 쿼리 점검 | H | 검색 결과 스크린샷 |
| **UF-03** | 제품 상세 정보 확인 | 전성분 목록, 기능성 태그(A), 일반 효능(B), 안전고지 표시 | 제품 ID 1, 380, 1423 | 상세 페이지 스크롤 QA | 태그 렌더링 조건 점검 | H | 상세 화면 스크린샷 |
| **UF-04** | 제품 화장대 등록 | [화장대 담기] 클릭 시 토스트 노출 및 개수 갱신 | 제품 ID 1, 2 | 화장대 등록 버튼 클릭 | API 4-16 응답 점검 | H | 화장대 화면 스크린샷 |
| **UF-05** | 2개 제품 비교 | 공통 성분 하이라이트, 차이 성분 대조표 렌더링 | 제품 ID 1 & 2 | 비교하기 진입 및 표 확인 | 비교 분석 서비스 점검 | H | 비교 결과 스크린샷 |
| **UF-06** | 루틴 분석 실행 | 메인 루틴 등록 후 판정 배지 4종 및 요약 출력 | 제품 ID 1 + 2 메인 루틴 | [루틴 분석하기] 실행 | 중복 분석 엔진 점검 | H | 분석 결과 스크린샷 |
| **UF-07** | 성분 정보 확인 | 성분 상세 진입 시 배합 목적, EWG, 주의 성분 확인 | 성분 ID 1 (정제수), 23 (향료) | 성분 클릭 진입 | 성분 사전 매핑 점검 | H | 성분 상세 스크린샷 |
| **UF-08** | 데이터 삭제 및 권한 | 탈퇴 확인 후 303 Redirect, 화장대 초기화 확인 | 등록된 게스트 세션 | `POST /me/delete` 실행 | CASCADE 및 쿠키 파기 | H | 탈퇴 후 홈 리다이렉트 |

---

## 8. 운영 정책 및 장애 대응 계획

### 8.1 서비스 장애 대응 절차 (Incident Response)
- **심각도 분류**:
  - **P0 (Critical)**: 메인 홈 접속 불가, 500 에러 다발, DB 연결 끊김 -> **즉시 롤백 및 긴급 점검 공지**.
  - **P1 (Major)**: 특정 제품 상세 조회 실패, 비교 분석 지연 -> **1시간 이내 핫픽스 배포**.
  - **P2 (Minor)**: UI 오탈자, 스타일 틀어짐 -> **차기 정기 배포 시 반영**.
- **장애 대응 책임자**: M (백엔드/인프라 리드)
- **대응 절차**: 장애 인지 -> Vercel 즉시 롤백 -> 팀 슬랙 상황 공유 -> 원인 분석 및 패치 -> 스테이징 검증 -> 프로덕션 재배포.

### 8.2 데이터 오류 및 누락 발견 시 대응 절차
- **책임자**: J (데이터 리드)
- 식약처 고시 변경, 성분 오기재 제보 접수 시 J가 `data/raw` 마스터 파일 수정 후 `check_seed.py` 무결성 통과 확인 -> M에게 DB 갱신 요청.

### 8.3 사용자 데이터 삭제 및 보관 정책 (Privacy Policy)
- **탈퇴 시 삭제 원칙**: 법령에 보관 의무가 없는 비회원 세션, 화장대, 루틴, 분석 기록은 탈퇴 즉시 DB에서 **원자적으로 영구 삭제(CASCADE DELETE)**해요.
- **백업본 내 개인정보 [DECISION REQUIRED]**: 물리적 일일 백업본 내 저장된 탈퇴 데이터의 법적 보관 주기(예: 30일 후 자동 파기) 정책 수립 필요.

### 8.4 운영 DB 백업 및 복구 정책 (Backup & Restore)
- **Supabase Free 플랜 특성**: 무료 플랜은 7일간의 자동 백업을 지원하나 시점 복구(PITR) 기능이 제한돼요.
- **비상 논리 백업 정책 [DECISION REQUIRED]**: 매주 정기적으로 `pg_dump`를 통한 스키마 및 마스터 데이터 백업본 로컬 오프사이트 보관 정책 결정 필요.

### 8.5 서비스 로그 및 오류 모니터링 [DECISION REQUIRED]
- 현재 Vercel Runtime Logs를 통해서만 에러 확인 가능.
- 출시 후 실시간 알림을 위한 **Sentry 또는 Datadog 연동 정책 수립 필요**.

### 8.6 외부 연동 서비스 대응
- Gemini API (이브 챗봇 연동 시): 분당 10회/일 2,000회 쿼터 초과 시 안전하게 템플릿/Mock 모드로 자동 폴백 처리.

---

## 9. 담당자별 업무 및 책임 (R&R Matrix)

| 역할 | 담당자 | 출시 전 필수 실행 업무 (D-Day 전) | 완료 조건 및 제출 증거 |
|:---:|:---:|:---|:---|
| **Frontend QA** | **H** | • Vercel 배포 URL 8대 사용자 흐름 실기기 QA<br>• 모바일 반응형 터치 영역(48px) 최종 점검 | 8대 사용자 흐름 정상 렌더링 스크린샷 및 QA 체크리스트 서명 |
| **Data Lead** | **J** | • Supabase 운영 DB 핵심 테이블 카운트 검증<br>• 트랙 B 20개 verified 태그 정합성 대조 | Supabase SQL Editor 조회 결과 테이블 및 데이터 정합성 승인서 |
| **Backend & Infra** | **M** | • Supabase 커넥션 풀링 및 환경변수 주입 검증<br>• Vercel 프로덕션 런타임 로그 무결성(500 에러 0건) 확인 | Vercel 배포 성공 로그, 런타임 로그 캡처, 인프라 정상 확인서 |
| **Project Manager** | **PM** | • 출시 전 체크리스트 종합 검토<br>• 잔여 리스크 승인 및 최종 GO / NO-GO 결정 | 최종 서비스 출시 승인서 (Sign-off) 발급 |

---

## 10. 출시 전 체크리스트 (Launch Readiness Checklist)

| 구분 | 우선순위 | 체크리스트 항목 | 담당 | 현재 상태 | 통과 기준 |
|:---:|:---:|:---|:---:|:---:|:---|
| 인프라 | **P0** | Supabase Session Pooler TLS 연결 정상 여부 | M | **PENDING** | 연결 지연 < 300ms, 실패 0건 |
| 데이터 | **P0** | 제품 1,600개 / 성분 2,751개 적재 확인 | J | **PENDING** | COUNT(*) 기대치 100% 일치 |
| 데이터 | **P0** | 성분 매핑 59,598건 및 고아 데이터 0건 | J | **PENDING** | 외래키 무결성 위반 0건 |
| 데이터 | **P0** | 트랙 B verified 20건 / rejected 5건 확인 | J | **PENDING** | 논문 검증 데이터 일치 |
| 기능/배포 | **P0** | Vercel 배포 성공 및 8대 플로우 200 OK | H / M | **PENDING** | 주요 페이지 렌더링 정상 |
| 보안 | **P0** | 회원 탈퇴 시 5개 테이블 CASCADE 삭제 | M | **PASS** | 코드 및 스키마 검증 완료 |
| 보안 | **P0** | `.env` 내 민감 키 미포함 및 Vercel 환경변수 격리 | M | **PASS** | 저장소 내 시크릿 노출 0건 |
| 모바일 UI | **P1** | 터치 영역 최소 48×48px 준수 여부 | H | **PASS** | TASK 05~07 검증 완료 |
| 문서 | **P2** | 공통규칙 196행 구버전 잔존 주석 정리 | M | **PENDING** | 출시 후 차기 문서 업데이트 |
| 모니터링 | **P2** | Sentry 에러 트래킹 연동 | M | **DECISION REQUIRED** | 출시 후 도입 검토 |

---

## 11. 리스크 및 미결정 사항 (Risks & Open Decisions)

### 리스크 요인 및 완화 방안
1. **Supabase Free 플랜 일시 중지 (Pause) 리스크**:
   - *위험*: 무료 프로젝트는 7일간 활성 트래픽이 없으면 자동으로 일시 중지(Pause)되어 서비스 접속 장애를 유발할 수 있어요.
   - *완화책 및 주의*: 단순 HTTP 헬스체크 호출이 Supabase의 인스턴스 일시 중지 정책을 확실하게 해결한다고 단정할 수 없으므로, 운영 담당자(M)의 대시보드 상태 상시 확인과 필요 시 유료(Pro) 플랜 전환 검토가 병행되어야 해요 `[DECISION REQUIRED]`.
2. **실시간 오류 관제 부재**:
   - *위험*: 배포 후 사용자가 겪는 예외가 즉시 개발진에게 슬랙/메일로 통보되지 않음.
   - *완화책*: 출시 초기 48시간 동안 M이 Vercel Runtime Logs를 집중 모니터링.

### 미결정 사항 (DECISION REQUIRED)
- **OD-01**: DB 논리 백업본(`pg_dump`)의 정기 보관 주기 및 저장소 위치 확정 필요.
- **OD-02**: 외부 에러 모니터링 SaaS(Sentry Free 등) 도입 시점 확정 필요.
- **OD-03**: 공통규칙 196행(`⏸ literature`) 삭제 반영 시점 확정 필요.

---

## 12. 최종 출시 판정 기준 (Release Decision Criteria)

릴리즈 회의에서 PM은 다음 3단계 기준으로 출시 여부를 최종 판정해요.

```mermaid
flowchart LR
    Start["출시 회의"] --> Check{"P0/P1 체크리스트\n전수 통과?"}
    Check -- "YES" --> DBCheck{"Supabase 5대 테이블\n카운트 100% 일치?"}
    Check -- "NO" --> NOGO["NO-GO (출시 보류)"]
    DBCheck -- "YES" --> VercelCheck{"Vercel 8대 플로우\nHTTP 200 통과?"}
    DBCheck -- "NO" --> NOGO
    VercelCheck -- "YES" --> GO["GO (정식 출시)"]
    VercelCheck -- "경미한 UI 이슈" --> CONDGO["CONDITIONAL GO (조건부 출시)"]
```

### 판정 기준 정의
- **GO (정식 출시)**:
  - P0 체크리스트 100% 통과.
  - Supabase 5대 테이블 카운트 100% 일치 확인 증거 확보.
  - Vercel 프로덕션 8대 사용자 플로우 정상 동작 확인.
  - 런타임 크리티컬 에러 0건.
- **CONDITIONAL GO (조건부 출시)**:
  - 핵심 기능 및 데이터 무결성은 완벽하나, 비치명적 UI/스타일 이슈가 일부 남아 당일 핫픽스를 전제로 오픈하는 경우 (PM 명시적 승인 필요).
- **NO-GO (출시 보류 및 롤백)**:
  - 데이터 불일치, DB 연결 실패, 개인정보 격리 누수, 런타임 500 에러 발생 시 즉시 출시 보류.

> [!IMPORTANT]
> **현재 프로젝트 출시 준비도 상태**: **`CONDITIONAL READY` 유지**  
> D-Day 실행 검증(Supabase 카운트 대조 및 Vercel 스모크 테스트)이 완료되어 증거가 기록되는 시점에 즉시 `GO`로 승격해요.

---

## 13. 출시 로드맵 개편 (TASK 10 ~ TASK 12 게이트 분리)

초기 계획의 자동 릴리즈 위험을 방지하기 위해, 출시 절차를 **3단계 독립 게이트(Gate)**로 명확히 분리해요.  
**TASK 10 또는 TASK 11이 완료되었다고 해서 자동으로 GO LIVE(정식 오픈) 처리되지 않으며**, 반드시 TASK 12에서 PM의 독립적인 출시 승인이 있어야 서비스가 공개돼요.

```mermaid
flowchart LR
    T10["TASK 10\nProduction 환경 검증\n(M / J)"] -->|게이트 1 통과| T11["TASK 11\n사용자 관점 통합 QA\n(H / PM)"]
    T11 -->|게이트 2 통과| T12["TASK 12\n최종 출시 승인 회의\n(PM 단독 결정)"]
    T12 -->|PM GO 선언| Live["GO LIVE\n정식 서비스 오픈"]
    T12 -.->|미해결 리스크 발견| NOGO["NO-GO\n출시 보류 및 보완"]
```

| 단계 | 작업명 | 주관 | 주요 검증 내용 | 완료 조건 (게이트 통과 기준) |
|:---:|:---|:---:|:---|:---|
| **TASK 10** | **Production 환경 검증** | M, J | • Supabase 대시보드 읽기 전용 카운트 조회<br>• Vercel 공식 도메인 200 OK 및 환경변수 확인 | 운영 DB 적재 실측 증거 및 Vercel 응답 로그 확보 |
| **TASK 11** | **통합 QA 및 E2E 검증** | H, PM | • 8대 핵심 사용자 흐름 실기기 E2E 검증<br>• 모바일 반응형 및 터치 영역 최종 점검 | 8대 흐름 정상 렌더링 스크린샷 및 결함 0건 증빙 |
| **TASK 12** | **최종 출시 승인** | PM | • 체크리스트 종합 감사 및 미해결 리스크 평가<br>• PM의 명시적 GO / NO-GO 결정 | **PM 단독 GO 승인 서명 (자동 오픈 불가)** |

---

## 14. Production DB 검증 안전성 원칙 및 테스트 데이터 격리

운영 DB(Supabase) 검증 과정에서 발생할 수 있는 데이터 오염 및 서비스 중단을 방지하기 위해 다음 안전 원칙을 엄격히 준수해요.

### 14.1 읽기 전용 쿼리 최우선 원칙
- 운영 DB 검증은 오직 **읽기 전용 SELECT 쿼리**만을 사용해요.
- `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE` 등 데이터를 변형하거나 스키마를 변경하는 SQL 구문의 임의 실행을 전면 금지해요.
- 마스터 데이터(`product`, `ingredient`, `functional_cosmetics_claim` 등)에 대한 임의 수정을 금지하며, 수정 필요 시 사전 정의된 시드 파이프라인만 이용해요.

### 14.2 실제 사용자 데이터 보호 및 변경 금지
- 서비스 오픈 전후를 막론하고 운영 DB에 존재하는 실제 사용자 세션(`app_user`), 화장대, 루틴 데이터를 임의로 열람, 수정, 삭제하지 않아요.
- 개인정보 보호를 위해 SQL 조회 결과 캡처 시 사용자 토큰 해시나 민감 정보가 포함되지 않도록 마스킹해요.

### 14.3 CASCADE 삭제 검증의 격리 수행 원칙
- `app_user` 삭제 시 연계 테이블이 연쇄 삭제되는 `ON DELETE CASCADE` 동작 검증은 **반드시 전용 테스트 사용자 계정으로만 수행**해요.
- 실제 사용자 데이터를 대상으로 탈퇴 테스트를 진행하는 행위는 엄격히 금지돼요.

### 14.4 테스트 데이터와 실제 사용자 데이터의 식별 기준 정의
- **식별 프리픽스**: 검증용으로 생성되는 모든 테스트 데이터는 식별 가능하도록 명확한 규칙을 적용해요.
  - 테스트 게스트 닉네임/프로필: `[QA_TEST]` 프리픽스 부여 (예: `[QA_TEST]_20261219_01`)
  - 테스트용 세션 생성 시 로그 또는 메모에 테스트 목적 및 담당자(H/M) 기록.
- **테스트 완료 후 즉시 정리**: E2E 삭제 흐름 검증(`POST /me/delete`)을 통해 테스트 완료 즉시 해당 테스트 사용자 데이터를 삭제하여 잔류를 방지해요.

### 14.5 운영 DB에서 수행할 수 없는 검증의 테스트 환경 분리
- 대량 부하 테스트, 네트워크 단절 모의 테스트, 파괴적 스키마 검증, 대규모 동시성 테스트 등은 **운영 DB에서 절대 수행하지 않아요**.
- 이러한 검증은 로컬 도커 PostgreSQL 환경(`docker run postgres:16`) 또는 완전히 격리된 별도의 Supabase 개발용 인스턴스에서만 진행해요.

---

## 15. Supabase 운영 정책 및 인프라 리스크 상세 검토

### 15.1 현재 확인된 Supabase 요금제 및 제약사항
- **요금제**: **Supabase Free Plan** 적용 중.
- **확인된 스펙 한도**:
  - 데이터베이스 용량: 최대 500MB (현재 마스터 데이터 약 15MB로 용량은 충분함)
  - 월간 외부 데이터 전송량(Egress): 5GB
  - 동시 연결 수 제한: 직접 연결 60개, 풀러 연결 수 제한 존재.

### 15.2 비활성화 및 일시 중지 정책 (Inactivity Pause)
- **정책 내용**: Free 프로젝트는 **7일간 연속으로 활동(API 호출 또는 대시보드 접속)이 없으면 데이터베이스가 자동으로 '일시 중지(Paused)'** 상태로 전환돼요.
- **리스크 및 주의점**:
  - 일시 중지 시 서비스 접속이 전면 차단되며, 복원에는 수 분의 지연이 발생해요.
  - **주기적인 헬스체크 HTTP 요청이 비활성화 정책을 확실하게 해결한다고 단정할 수 없어요.** (Supabase 내부 판단 기준에 따라 단순 엔드포인트 핑이 프로젝트 활성 트래픽으로 인정되지 않을 수 있음)
  - *대응*: 운영 담당자(M/J)의 정기적인 프로젝트 상태 확인 및 출시 후 서비스 트래픽 모니터링을 통해 필요 시 유료(Pro Plan, 월 $25) 전환 여부를 결정해야 해요 `[DECISION REQUIRED]`.

### 15.3 데이터 백업 정책 및 복구 가능 범위
- **일일 백업**: Supabase Free 플랜은 최대 7일간의 일일 자동 백업 스냅샷을 제공해요.
- **복구 범위 한계**: 시점 복구(PITR, Point-in-Time Recovery)는 무료 플랜에서 지원되지 않으므로 특정 분/초 단위의 롤백은 불가하며, 일 단위 스냅샷 복구만 가능해요.
- **복구 목표 수준 (RTO/RPO)**: 공식 RTO(복구 소요 시간) 및 RPO(복구 시점 목표)가 정의되지 않은 상태예요 `[UNVERIFIED - 정책 결정 필요]`.

### 15.4 커넥션 풀링 정책 (Connection Pooling)
- **풀러 설정**: Vercel의 서버리스 함수가 수백 개로 스케일아웃될 때 DB 커넥션 고갈을 방지하기 위해 Supabase Session Pooler(포트 5432 또는 6543)를 경유하도록 설정됨.
- **클라이언트 옵션**: `backend/common/db_settings.py`에서 `pool_size=1`, `max_overflow=0`, `prepare_threshold=None`, `sslmode=require`를 강제하여 커넥션 누수를 차단함 `[PASS]`.

### 15.5 운영 DB 접근 권한 및 보안 통제
- **권한 격리**: 프로덕션 DB 관리자 암호 및 연결 URL은 M(인프라)과 J(데이터)에게만 제한적으로 부여되어 있으며, 코드 저장소나 공개 문서에 절대 커밋되지 않음 `[PASS]`.
- **API 키 통제**: 프론트엔드에서 Supabase REST API를 직접 호출하지 않고 모든 요청이 FastAPI 백엔드를 통과하도록 아키텍처가 격리됨 `[PASS]`.

---

## 16. 개인정보 및 백업 정책 결정 사항 (Ghost Data 위험 관리)

개인정보 보호법 준수 및 탈퇴자 데이터 권리 보장을 위해 운영 DB와 백업 스냅샷 간의 괴리 문제를 명확히 인식하고 대응 정책을 수립해요.

### 16.1 운영 DB 삭제와 백업본 삭제의 차이
- **운영 DB**: 사용자가 탈퇴(`POST /me/delete`)하면 외래키 `ON DELETE CASCADE`에 의해 실시간으로 `app_user`, `user_profile`, `user_vanity_product`, `user_routine_item`, `analysis_run`, `comparison_run`에서 데이터가 즉시 완전 삭제돼요.
- **물리 백업본(스냅샷)**: 탈퇴 이전에 생성된 DB 물리 백업 스냅샷 파일 내부에는 탈퇴자의 개인정보가 여전히 바이너리 형태로 남아 있어요.

### 16.2 백업 복구 시 고스트 데이터 재생성 위험 (Ghost Resurrection Risk)
- ⚠️ **위험 시나리오**: 장애 발생으로 인해 운영 DB를 과거 백업본(예: 3일 전 스냅샷)으로 전면 롤백 복원할 경우, **이미 탈퇴하여 삭제되었던 사용자의 개인정보가 DB에 되살아나는(Ghost Resurrection) 중대한 법적/기술적 결함**이 발생할 수 있어요.
- **예방 대책 [DECISION REQUIRED]**:
  1. 백업 복원 시 실행할 '탈퇴 로그 기반 재삭제 스크립트' 준비 필요성 검토.
  2. 또는 MVP 단계에서는 회원 식별 정보(이메일, 비밀번호, 실명)를 수집하지 않고 익명 게스트 세션만 운용하므로, 해당 위험도를 '낮음'으로 평가하되 약관에 복구 시 세션 무효화 가능성을 명시하는 방안 검토.

### 16.3 백업 보존 기간 및 파기 기준
- 백업 파일의 최대 보존 기간(예: 7일 후 자동 만료)을 초과한 백업본은 물리적으로 영구 파기되어야 해요.
- 법적 보존 근거(전자상거래법상 계약/대금 결제 기록 등)가 MVP에는 존재하지 않으므로, 백업본의 보존 주기는 순수 재해 복구용 최단 기간(7일)으로 한정할 것을 권고해요 `[DECISION REQUIRED - 법률/정책 검토 필요]`.

### 16.4 개인정보 삭제 요청에 대한 운영 대응 절차 (SOP)
1. 사용자가 앱 내 [내 정보 전체 지우기] 버튼을 누르면 자동 처리됨.
2. 문의처를 통해 수동 삭제를 요청하는 경우:
   - 본인 확인 (발급된 게스트 토큰 쿠키 식별자 또는 세션 정보 확인)
   - 관리자(M)가 `DELETE FROM app_user WHERE user_id = :target_user_id;` 실행
   - 트랜잭션 커밋 확인 및 요청자에게 24시간 내 삭제 완료 회신
   - 작업 일지에 삭제 일시 및 처리자 기록 (개인정보는 기재 금지)

---

## 17. 출시 승인 단계별 게이트 (Launch Approval Gates)

출시 준비도를 엄격히 통제하기 위해 아래 3단계 게이트를 순차적으로 통과해야만 해요.

### 게이트 1: TASK 10 (Production 환경 검증 게이트)
- **통과 조건**:
  1. Supabase Dashboard SQL Editor에서 4.2절 SELECT 쿼리 실행 결과 5대 테이블 카운트 100% 일치 증빙 확보.
  2. Vercel 배포 도메인 접속 시 HTTP 200 OK 및 주요 헤더 정상 확인.
  3. M과 J의 [Production 인프라 검증 완료 보고서] 서명 완료.
- **미통과 시**: TASK 11로 진입 불가. 원인 분석 후 인프라 재정비.

### 게이트 2: TASK 11 (통합 QA 및 사용자 흐름 검증 게이트)
- **통과 조건**:
  1. 실제 운영 URL에서 8대 핵심 사용자 흐름 실기기 E2E 테스트 수행 완료.
  2. 모바일/데스크톱 렌더링 결함 0건, P0/P1 버그 0건 확인.
  3. H와 M의 [운영 E2E QA 결과 보고서] 서명 완료.
- **미통과 시**: TASK 12로 진입 불가. 긴급 버그 핫픽스 후 재테스트.

### 게이트 3: TASK 12 (최종 출시 승인 회의 게이트)
- **통과 조건**:
  1. 게이트 1 및 게이트 2 증빙 전수 접수.
  2. 백업/장애 대응 비상 연락망 가동 확인.
  3. **PM(M)의 명시적 `GO` 판정 선언 및 출시 승인서 최종 서명**.
- **결과**: `GO` 승인 즉시 공식 마케팅/서비스 오픈 개시.

---

## 18. TASK 10 진입 조건 및 체크리스트

다음 조건이 모두 충족되었을 때 비로소 `TASK 10. Production 환경 검증`을 시작할 수 있어요.

- [x] TASK 09.1 운영 안전성 및 출시 게이트 보완 계획서 PM 승인 완료
- [ ] Supabase 운영 DB 검증용 읽기 전용 쿼리문 준비 완료 (4.2절)
- [ ] Vercel 배포 도메인 및 관리자 대시보드 접근 권한 확인 완료 (M)
- [ ] 운영 DB 직접 수정/삭제 금지 원칙 팀 전체 공지 완료
- [ ] 검증 실패 시 Vercel 롤백 절차 숙지 완료 (M)
- [ ] 검증 담당자 M과 J의 D-Day 검증 시간대(오전 09:00~11:00) 상호 확정 완료

위 체크리스트가 확인되면 PM은 공식적으로 **`TASK 10 시작`**을 선언해요.
