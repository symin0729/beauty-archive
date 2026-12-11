# 피그마(Figma) 화면 스크린샷 보관함

기존 피그마 화면의 PNG, JPG 스크린샷 이미지를 화면 설계서(`docs/planning/02_screen-design.md`) 구조별로 보관하는 폴더입니다.
프론트엔드 화면 구현 및 스타일 가이드 참고용으로 활용합니다.

- 기본 경로: `frontend/assets/img/figma/`
- 웹 접근 경로(FastAPI static): `/static/img/figma/<폴더명>/<파일명>`

---

## 📂 폴더 구조 안내

| 폴더명 | 화면 ID / 이름 | 관련 템플릿 경로 |
|---|---|---|
| `S-00_시작` | S-00 서비스 시작 (스플래시/로그인 연계) | `frontend/features/profile/start.html` |
| `S-00-1_프로필` | S-00-1 프로필 설정 | `frontend/features/profile/profile.html` |
| `S-00-2_개인정보처리방침` | S-00-2 개인정보 처리방침 | `frontend/features/profile/privacy.html` |
| `S-01_내화장대` | S-01 내 화장대 (메인 화면, 루틴, 선택 삭제) | `frontend/features/vanity/vanity.html` |
| `S-01-1_제품검색_추가` | S-01-1 제품 검색 및 루틴 담기 | `frontend/features/products/search.html` |
| `S-02_통합분석` | S-02 통합 분석 결과 리포트 (#1, #2, #3) | `frontend/features/analysis/result.html` |
| `S-02-1_제품교체` | S-02-1 교체할 제품 고르기 | `frontend/features/analysis/replace.html` |
| `S-03_제품간비교_담기` | S-03 제품 간 비교 분석 (제품 담기) | `frontend/features/products/search.html` |
| `S-03-1_제품간비교_결과표` | S-03-1 제품 간 비교 분석 결과 표 | `frontend/features/analysis/compare.html` |
| `S-04_내기록` | S-04 내 분석/비교 기록 목록 | `frontend/features/analysis/history.html` |
| `common_공통` | 공통 컴포넌트 (모달/확인, 에러, 헤더, 탭바 등) | `frontend/common/` |
