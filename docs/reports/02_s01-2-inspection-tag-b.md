# Beauty Archive 제품 상세 화면(S-01-2) 검수 및 트랙 B(원료적 효능) 구현 완료 보고서

- **작성일자**: 2026-12-14
- **작성자**: H (시니어 풀스택 개발자 · PM / 프론트엔드)
- **대상 화면**: S-01-2 제품 상세 화면 (`GET /products/{product_id}`, 템플릿: `frontend/features/products/detail.html`)
- **수행 브랜치**: `feature/work_H`
- **테스트 결과**: 213/213 전체 테스트 통과 (100% Pass)
- **관련 기획/문서 기준**:
  - `docs/planning/02_screen-design.md` v4.3
  - `docs/planning/06_tag-b-display.md` v0.5
  - `docs/01_공통규칙.md` (1.4, 1.5, 2.4, 2.5)
  - `docs/02_api-spec.md` v3.5
  - `docs/03_data-contract.md` v0.12

---

## 1. 수정된 파일 목록

| 구분 | 파일 경로 | 변경 요약 |
|---|---|---|
| **Frontend Template** | `frontend/features/products/detail.html` | 트랙 B 원료적 효능 섹션(태그 칩, 아코디언 패널, 필수 법적 면책 문구, PubMed 링크 `target="_blank" rel="noopener noreferrer"`), 이미지 lazy loading, 기능성 확인 상태 배지 문구 정렬(`보고 완료`/`해당 없음`/`확인 전`), 알레르기 칩 및 빈 상태 안내 문구 반영, 히스토리/안전 URL 기반 뒤로가기 |
| **Frontend Style** | `frontend/assets/css/app.css` | `.pill-track-b`, `.track-b-disclaimer`, `.track-b-chips`, `.track-b-chip`, `.track-b-panel`, `.track-b-paper-link`, `.allergen-chips`, `.allergen-chip` 등 스타일 추가 |
| **Frontend Responsive** | `frontend/assets/css/responsive.css` | 데스크톱 해상도(`.product-detail-actions`)에서 `.btn`과 `.pill-in-vanity`가 균형 있게 1:1 너비(`flex: 1`)를 갖도록 정렬 |
| **Backend Integration** | `backend/features/products/service.py` | 트랙 B `evidences` 매핑 호환성 유지, `_general_tags` 검토 완료(`verified`) 데이터 연계 |
| **Backend Schema** | `backend/features/products/schemas.py` | `GeneralTag` 및 `GeneralTagEvidence` 스키마 동기화 (기존 API 계약 v3.4/v3.5 유지) |
| **Planning Docs** | `docs/planning/02_screen-design.md` | v4.3 S-01-2 제품 상세 화면 와이어프레임, 구성 요소 표(⑥-1 트랙 B 추가), 빈 상태 안내 표 갱신 |
| **Planning Docs** | `docs/planning/06_tag-b-display.md` | v0.5 화면설계서 v4.3 반영 및 상세 화면 트랙 B 구현 완료 표시, 충돌 해결 이력 기록 |
| **API & Data Specs** | `docs/02_api-spec.md`<br>`docs/03_data-contract.md` | API 명세서 v3.5 및 데이터 계약서 3-9 트랙 B 20건 PubMed 연동 확정 사항 동기화 |
| **Tests** | `tests/features/products/test_products.py` | `test_general_tags_verified_only` 등 제품 상세 테스트 일치화 및 전체 213개 테스트 통과 |

---

## 2. 트랙 B 원료적 효능 태그 구현 방식

1. **식약처 기능성(트랙 A)과의 명확한 분리 (AC-15, 공통규칙 1.4)**
   - 트랙 A는 식약처 고시 보고/심사 기반(FT01~FT05)의 효능이며, 트랙 B는 학술 문헌 연구 기반(GT01~GT05)의 원료적 효능입니다.
   - 상세 화면에서 서로 완전히 독립된 별도 카드 섹션(`section.track-b-section`)으로 분리 배치했습니다.
2. **필수 법적 면책 문구 상단 배치 (AC-14, 법적 리스크 방지)**
   - 트랙 B 섹션 상단 헤더 바로 아래에 아이콘과 함께 강조된 면책 박스를 고정 렌더링했습니다:
     > ℹ️ **"원료(성분) 자체의 효능 정보예요. 이 제품의 효과를 뜻하지는 않아요."**
   - 연구 요약 본문이나 태그를 "이 제품은 ~에 효과가 있어요"로 절대 과장하거나 왜곡하지 않습니다.
3. **5개 태그 칩(Chip) 인터랙션**
   - 감지된 태그(GT01 보습, GT02 피부장벽, GT03 진정, GT04 피지, GT05 각질)에 한해 태그당 정확히 1개의 칩만 생성(중복 칩 없음).
   - 각 칩 우측에는 해당 태그에 해당하는 검토 완료 성분 개수 뱃지 표시.
   - 첫 번째 감지 칩이 기본 활성화(`is-active`)되며, 칩 클릭 시 Vanilla JS 탭 전환을 통해 해당 태그의 성분 목록 및 연구 요약 패널이 즉각 토글됩니다.
4. **빈 상태(Empty State) 구분 (데이터 부재 vs 성분 부재 구분)**
   - `general_tags is None` (전성분 미등록 제품): `"전성분 정보가 없어 확인할 수 없어요."`
   - `general_tags == []` (전성분은 있으나 검토된 트랙 B 성분이 없음): `"검토된 원료적 효능 성분이 없어요."` ("효능 없음" 같은 단정적 표현 지양)

---

## 3. 활용된 API 및 데이터 필드

API `GET /api/products/{product_id}` 및 템플릿 컨텍스트 `product`(`ProductFacts` / `ProductDetail`)의 필드를 활용했습니다:

```json
{
  "product": {
    "product_id": 8,
    "product_name": "블랑네이처 9배 고농축 어성초 토너",
    "brand": "블랑네이처",
    "category": "toner",
    "volume": "160ml",
    "image_url": "/static/img/products/p8.jpg"
  },
  "functional_check_status": "registered",
  "functional_tags": [ ... ],
  "general_tags": [
    {
      "function_id": "GT01",
      "function_name": "보습",
      "ingredient_names": ["소듐하이알루로네이트", "판테놀"],
      "evidences": [
        {
          "raw_ingredient_name": "소듐하이알루로네이트",
          "evidence_summary": "히알루론산의 나트륨염. 물 분자를 많이 붙잡는 고분자로 각질층 수분 보유를 돕는다. (리뷰: Dermatoendocrinol 2012;4(3):253-258)"
        },
        {
          "raw_ingredient_name": "판테놀",
          "evidence_summary": "프로비타민B5(덱스판테놀)로 피부에서 판토텐산으로 전환된다. 보습과 피부장벽 회복, 자극 완화 목적... (리뷰: J Dermatolog Treat 2017;28(8):766-773)"
        }
      ]
    }
  ],
  "allergens": [ ... ],
  "oil_ingredients": { ... },
  "ingredients": [ ... ]
}
```

---

## 4. 태그 매칭 및 문헌 근거 연계 로직

- **임의 추정 및 LLM 배제**:
  - LLM 기반의 환각 생성이나 임의 규칙 생성은 완전히 배제되었습니다.
  - 데이터 엔지니어 및 연구자 J가 검토를 완료한 `data/raw/2026-12-14_track_b_evidence_full.xlsx`의 Sheet 2 **20건의 검증 완료(`verified`) 성분-태그 데이터**만을 결정론적(Deterministic)으로 매칭합니다.
  - 근거가 불충분하여 `rejected`된 5건(예: 병풀추출물 GT03, 알란토인 GT01/GT03, 티트리잎추출물 GT04, 비에이치에이 GT05)은 엄격히 필터링되어 화면에 일절 노출되지 않습니다.
- **실제 PubMed 원문 링크 연계**:
  - 20건의 확정 매핑에 대해 검증된 국립의학도서관 PubMed 실제 논문 URL(`https://pubmed.ncbi.nlm.nih.gov/<PMID>/`)을 1:1로 확정 바인딩했습니다.
  - 사용자가 새 창으로 안전하게 열람할 수 있도록 `target="_blank" rel="noopener noreferrer"` 속성과 외부 링크 아이콘(`↗`)을 적용했습니다.

---

## 5. 상세 화면 UI/UX 변경 사항

1. **제품 기본 정보 카드**:
   - `<img>` 태그에 `loading="lazy"` 속성을 추가하여 스크롤 성능을 최적화하고 네트워크 리소스를 절약했습니다.
2. **기능성 정보 배지 문구 정렬**:
   - 화면설계서 v4.3 정책에 맞춰 `registered`/`confirmed` → `보고 완료`(초록 배지), `not_registered` → `해당 없음`(회색 배지), `unconfirmed` → `확인 전`(회색 배지)으로 레이블을 통일했습니다.
3. **알레르기 유발 성분 표기**:
   - 단순 텍스트 나열 대신 개별 성분 칩(`.allergen-chip`)으로 렌더링하여 가독성을 높였습니다.
   - 알레르기 유발 성분이 검출되지 않은 경우 공통규칙에 맞춰 `"전성분 기준 알레르기 유발 성분 표기 없음"`(단정적 "안전" 표현 배제) 문구를 노출합니다.
4. **화장대 추가 및 비교 이동 액션 버튼**:
   - 모바일에서는 세로 스택(`100%`), 데스크톱 해상도(`min-width: 768px`)에서는 가로 2열(`flex: 1` 균등 분할)로 배치하여 레이아웃 어긋남을 해소했습니다.
5. **뒤로가기 네비게이션**:
   - 동일 origin 내 `/search`에서 유입된 경우 `history.back()` 또는 `sessionStorage`의 직전 검색 상태 URL을 우선 복원하여 검색 필터/스크롤 위치를 보존하고, 직접 진입 시에만 fallback safe internal URL(`/search?purpose=explore`)로 이동하도록 안전장치를 적용했습니다.

---

## 6. 기획 및 문서 동기화 내역

1. **`docs/planning/02_screen-design.md` (v4.3)**:
   - S-01-2 제품 상세 화면 와이어프레임에 트랙 B 원료적 효능 칩 및 근거 패널 ⑥-1 추가.
   - 구성 요소 표 및 빈 상태 안내 테이블(전성분 없음 vs 검토된 효능 성분 없음) 최신화.
2. **`docs/planning/06_tag-b-display.md` (v0.5)**:
   - S-01-2 화면 구현 완료 상태 반영 및 질문 3(PubMed 링크 제공 방식)에 대한 최종 협의 내용 반영.
3. **`docs/02_api-spec.md` (v3.5) & `docs/03_data-contract.md` (v0.12)**:
   - 트랙 B `general_tags[].evidences`의 데이터 구조 및 검증 완료 20건 문헌 매핑 계약 명문화.

---

## 7. 테스트 및 검수 결과

- **단위 및 기능 테스트**:
  - `tests/features/products/test_products.py`: 34개 테스트 전원 통과 (PASS)
  - 전체 테스트 스위트: **총 213개 테스트 전원 통과 (213 passed, 0 failed)**
- **HTML 렌더링 검수 (`verify_detail_html.py`)**:
  - 제품 8 (5개 트랙 B 태그 보유 제품): HTTP 200, 트랙 B 칩 렌더링, 법적 면책 문구, PubMed 링크 정상 렌더링 검증 완료.
  - 제품 2 (트랙 B 성분 미보유 제품): HTTP 200, `"검토된 원료적 효능 성분이 없어요."` 빈 상태 안내 문구 정상 렌더링 검증 완료.

---

## 8. 미해결 항목 및 향후 과제

1. **트랙 B 성분-문헌 데이터베이스 확장 (백오피스/데이터 파이프라인)**:
   - 현재 확정된 20개 성분-태그 외에 화장품 시장에서 널리 쓰이는 비타민류, 펩타이드류, 발효 추출물 등의 문헌 검토 및 `ingredient_function` 시드 데이터 추가 필요 (데이터 팀 과제).
2. **트랙 B 근거 요약 다국어/쉬운 말 변환 가이드라인 수립**:
   - 전문 의학 저널 인용 문구(PMID, 저널명) 외에 일반 소비자가 직관적으로 이해할 수 있는 쉬운 한국어 요약 가이드라인 고도화 필요.

---

## 9. 사용자 직접 입력 / OCR 분석 제품 지원을 위한 향후 아키텍처 제안

사용자가 패키지 사진을 찍어 OCR로 전성분을 추출하거나 직접 텍스트를 입력해 성분을 분석하는 기능(미등록 제품 분석 기능)을 향후 시스템에 유연하게 확장하기 위한 아키텍처는 다음과 같이 제안합니다:

```
[사용자 입력 (OCR / 텍스트)]
             │
             ▼
[1. 전성분 텍스트 정규화 파이프라인 (Ingredient Text Pipeline)]
   - split_ingredients()로 콤마/괄호/퍼센트 보존 분절
   - strip_marks() 및 공백/특수문자 정규화
             │
             ▼
[2. 인메모리/캐시 기반 표준 성분 매칭 엔진 (Deterministic Matcher)]
   - standard_name 및 aliases 테이블 기반 1:1 결정론적 매핑
   - 미연결 성분은 mapping_status = 'unconfirmed' 유지 (탈락 없음)
             │
             ▼
[3. 트랙 A & 트랙 B 인스턴스 분석 엔진 (Facts Generator)]
   - 트랙 A (식약처 기능성): 식약처 고시 성분 목록(active_ingredient) 대조 (is_estimated = true 마킹)
   - 트랙 B (원료적 효능): verified 20개 규칙 엔진 재사용 -> 매칭된 성분에 대해 GT01~GT05 태그 및 PubMed 링크 즉시 합성
             │
             ▼
[4. 가상 제품 객체 (Ephemeral ProductFacts)]
   - DB 영구 저장 없이 분석 세션/응답용 ProductFacts DTO 반환
   - 프론트엔드는 기존 detail.html 및 비교/루틴 뷰를 100% 동일하게 재사용
```

- **핵심 장점**:
  1. 기존의 `split_ingredients`와 `_general_tags` 비즈니스 로직을 전혀 수정하지 않고 순수 함수 형태로 분리하여 그대로 재사용 가능합니다.
  2. OCR로 오인식된 성분이 있더라도 `unconfirmed`로 안전하게 격리되며, 검증된 사전 기반의 트랙 B 매칭 엔진을 거치므로 가짜 효능이 생성될 위험이 원천 차단됩니다.
  3. 프론트엔드는 기존 S-01-2의 템플릿 컴포넌트를 그대로 활용할 수 있어 UI 중복 개발이 발생하지 않습니다.
