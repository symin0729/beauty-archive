# 온보딩 화면 개선안(선택 피부정보 동의) UI 구현 및 처리 로직 연동 v1.0

> **작업 목적**: 온보딩 화면 개선안 SVG 시안(`온보딩 화면 개선안(선택 피부정보 동의).svg`)을 기준으로 약관 동의 바텀시트 UI를 정밀 개편하고, `[선택] 피부 상태 정보 수집·이용 동의` 항목 및 서버 저장·권한 격리 로직을 구현합니다.  
> **작성 일자**: 2026-12-28  
> **작성자**: H (프론트엔드 · PM)  
> **코드 변경 여부**: 수반 (프론트엔드 템플릿, 백엔드 스키마/서비스/페이지, 단위 및 통합 테스트)

---

## 1. 확정 사항

1. **시안(SVG) 디자인 정합성 준수**:
   - 체크박스: `22px × 22px`, 라운드 `6px`, 미선택 보더 `1.6px #9CA3AF`, 선택 배경 `#4A6CF7`.
   - 구분선: 필수 동의 블록과 선택 동의 블록 사이에 1px `#F3F4F6` 구분선 배치.
   - 액션 버튼: 높이 `54px`, 라운드 `16px`, 버튼 배경 `#4A6CF7`.
   - 텍스트/뱃지: `[선택]` 뱃지(`#6B7280`), 타이틀 `피부 상태 정보 수집·이용 동의` (`font-weight: 700; color: #1F2937`), 하단 보조 설명 `붉은기·트러블 등 피부 상태 정보 수집 및 보관` (`font-size: 11.5px; color: #6B7280;`).
2. **전체 동의와의 독립성 보장**:
   - 필수 항목은 `class="req-term-check"`, 선택 항목은 `class="opt-term-check"`로 분리.
   - '전체 동의' 클릭 시 필수 항목들만 일괄 토글되며, 선택 약관은 절대 자동 체크되지 않고 사용자의 독립적 선택을 유지.
3. **서버 저장 및 스키마 확장**:
   - `app_user` 테이블에 `skin_condition_agreed` (`INTEGER NOT NULL DEFAULT 0`) 및 `skin_condition_agreed_at` (`TEXT`, ISO-8601) 컬럼을 추가하여 게스트 및 회원 상태 전체에서 단일 진실 공급원 유지.
4. **미동의 사용자의 서비스 이용 보장 및 데이터 격리**:
   - 선택 약관에 동의하지 않아도 온보딩 통과 및 화장대, 성분 분석, 루틴/메모 기록 등 일반 서비스는 정상 이용 가능.
   - 다이어리 저장 시 선택 동의가 없는 경우 `skin_conditions`는 빈 배열(`[]`)로 저장되어 피부 민감 정보 저장을 원천 차단.
   - 피부 상태 정보만 단독 제출한 경우 동의 안내 메시지(`INVALID_REQUEST`) 반환.
5. **상세 모달 연동**:
   - 선택 동의 항목의 '자세히' 버튼 클릭 시 `skinConditionModal` 오픈.
   - 법적 조항 및 보유 기간은 임의 생성하지 않고 승인된 플레이스홀더(`[보유 기간 정책 확정 후 반영 예정 / 회원 탈퇴 또는 동의 철회 시 즉시 파기]`) 유지.

---

## 2. 현재 구현

1. **DB 스키마 (`backend/common/schema.sql`, `backend/common/schema_postgres.sql`)**:
   - `app_user`에 `skin_condition_agreed`, `skin_condition_agreed_at` 반영.
   - 기존 로컬 SQLite DB 마이그레이션 완료.
2. **저장소 및 비즈니스 로직 (`backend/features/profile/repository.py`, `service.py`, `pages.py`)**:
   - `insert_guest_user`: 선택 동의 플래그 및 일시 저장.
   - `update_skin_condition_consent`: 기존 사용자/회원의 선택 동의 갱신 지원.
   - `save_diary_record` / `update_diary_record_by_id`: `has_skin_consent` 확인을 거쳐 미동의 사용자의 피부 상태 필터링 및 단독 제출 가드.
3. **프론트엔드 UI (`frontend/features/profile/start.html`)**:
   - 바텀시트(#step2Screen) 내 선택 동의 블록(`#optional-consent-skin-condition`) 신설.
   - `skinConditionModal` 추가 및 ESC 키 이벤트 처리 등록.
   - CSS 스타일링 변수 및 SVG 디자인 토큰 동기화.
4. **테스트 스위트 (`tests/features/profile/test_start.py`, `tests/test_diary.py`)**:
   - `test_start_with_optional_skin_condition_agreed`, `test_start_without_optional_skin_condition_agreed`
   - `test_start_returning_user_can_update_optional_consent`
   - `test_start_html_contains_optional_skin_condition_consent`
   - `test_diary_declined_skin_consent_still_allows_general_use`
   - `test_diary_declined_skin_consent_only_skin_conditions_rejected`

---

## 3. 문제점

- 기존 온보딩 화면에는 필수 이용약관/비의료정보 확인만 존재하여, 다이어리 기능 고도화에 따라 추가된 민감 피부 상태 정보(트러블, 붉은기 등) 수집에 대한 명시적 개인정보보호법상 선택 동의 절차가 부재했음.
- 전체 동의를 누를 때 무분별하게 선택 동의까지 강제 체크되는 다크패턴 위험성이 있었음.

---

## 4. 제안 사항

- 마이아카이브(`/me`) 또는 설정(`/profile`) 화면에 '피부 상태 정보 수집·이용 동의 철회/변경' 토글 UI를 추가하여 온보딩 이후에도 사용자가 언제든지 선택 약관 동의 상태를 조회하고 철회할 수 있도록 설정 메뉴 연계를 제안합니다. (백엔드 `update_skin_condition_consent`는 준비 완료)

---

## 5. 수정 대상 및 내용 상세

| 파일 경로 | 수정 내용 |
|---|---|
| `backend/common/schema.sql` | `app_user` 테이블에 `skin_condition_agreed`, `skin_condition_agreed_at` 컬럼 추가 |
| `backend/common/schema_postgres.sql` | PostgreSQL 스키마 동일 반영 |
| `backend/features/profile/repository.py` | 게스트 생성 시 선택 동의 저장 및 동의 조회/수정 SQL 함수 신설 |
| `backend/features/profile/service.py` | 온보딩 게스트 생성 파라미터 확장 및 다이어리 피부정보 저장 시 동의 검증 가드 구현 |
| `backend/features/profile/pages.py` | `POST /start`에서 `skin_condition_agreed` 파싱 및 다이어리 템플릿 연계 |
| `frontend/features/profile/start.html` | SVG 시안 기준 선택 동의 체크박스, 스타일, 안내 모달 및 스크립트 분리 구현 |
| `tests/conftest.py` | 기본 게스트 픽스처 동의 필드 보완 |
| `tests/features/profile/test_start.py` | 온보딩 선택 약관 저장, 미동의 가입, 재동의 업데이트, UI/스크립트 격리 테스트 추가 |
| `tests/test_diary.py` | 미동의 사용자의 일반 다이어리 사용 보장 및 피부 상태 저장 제한 검증 테스트 추가 |

---

## 6. 미검증 사항

- 실제 프로덕션 법무 검토 완료 후 확정될 최종 개인정보 처리방침의 피부정보 보유 및 파기 상세 기간 (현재는 플레이스홀더로 안전하게 처리됨).
