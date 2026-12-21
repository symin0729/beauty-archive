"""설정 한곳 모음 (공통규칙 1.6, 1.7).

- 비밀 값(DB 주소, API 키)은 코드에 적지 않고 `.env`에서 읽는다.
- 데이터 버전·규칙 버전은 여기서만 바꾼다. 분석 결과에 그대로 저장·반환한다 (AC-10).
"""

import os
from pathlib import Path

from backend.common.env import load_environment

# 저장소 맨 위 폴더 (어디서 서버를 켜도 경로가 같도록)
BASE_DIR = Path(__file__).resolve().parent.parent

load_environment(BASE_DIR)

APP_ENV = os.getenv("APP_ENV", "dev").strip().lower() or "dev"
# 운영에서는 DB 설정 누락으로 로컬 파일을 만드는 일을 막아요.
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if APP_ENV == "production" and not DATABASE_URL:
    raise RuntimeError("배포에서는 DATABASE_URL을 꼭 설정해 주세요.")
if not DATABASE_URL:
    DATABASE_URL = f"sqlite:///{BASE_DIR / 'beauty_archive.db'}"

# 분석 결과에 붙는 버전 (API 명세서 4-8, 4-11 예시와 같은 형식)
DATA_VERSION = "2026-12-15.1"  # H-10·J-9: 순수 상품명 clean_name 적재
RULE_VERSION = "0.3.0"  # 12-14: 고시 성분을 식약처 기능성 데이터 주성분 기준으로 (공통규칙 2.5). 0.2.0(12-13 J1): 🟠 = 같은 기능성 태그·고시 성분 11개, 🟡 = 제외된 제품이 있을 때만
# 루틴 분석 기능성 태그를 검토 끝난(verified) 줄만 셀지 (J-4 답 B). J M-13이 12-14 오전까지 안 끝나면
# 발표판은 False(모든 줄 세기)로 바꾸고, 끝나면 True로 되돌린다 (planning/05 질문 3)
FUNCTIONAL_TAGS_VERIFIED_ONLY = True
# 태그 체계 버전 (FT01~FT05). 태그가 바뀌면 올리고, data/seed/functions.csv·functional_claims.csv와 같게 맞춘다.
# 🔶 첫 값 "1.0"은 M 제안 (공통규칙 1.6)
TAXONOMY_VERSION = "1.0"
# 정책 동의 문구 버전 (화면설계서 2-6-1). 문구를 바꾸면 새 날짜로 올리고 다시 동의를 받는다.
TERMS_VERSION = "2026-12-10"
# 개인정보 처리방침 문의처 (화면설계서 8-2, 정책 문서 2-6). 12-11 M: 🔶 예시 주소로 넣어 둠.
# 실제 팀 메일이 생기면 여기 한 줄만 바꾼다. example.com은 예시 전용 주소라 메일이 가지 않는다.
PRIVACY_CONTACT: str | None = "beautyarchive.team@example.com"

# 루틴: 기본은 아침(day), 저녁(night) 루틴이며, 사용자 추가 시 sub1, sub2(최대 2개)가 확장됩니다.
ROUTINE_TYPES = ("day", "night", "sub1", "sub2")
ROUTINE_LABELS = {"day": "아침 루틴", "night": "저녁 루틴", "sub1": "추가 루틴 1", "sub2": "추가 루틴 2", "main": "아침 루틴"}
ROUTINE_STEPS = ("cleanser", "toner", "ampoule", "lotion/cream", "suncare")  # 제품 category 값 그대로
CATEGORY_LABELS = {"cleanser": "클렌저", "toner": "토너", "ampoule": "앰플", "lotion/cream": "로션/크림", "suncare": "선케어"}

# 실행 환경. 배포 서버의 .env에는 APP_ENV=production 을 적는다.
# 개발용 화면 미리보기(/dev/preview)는 배포가 아닐 때만 켠다 (backend/dev/preview.py)
DEV_PREVIEW_ENABLED = APP_ENV != "production"
# 모의 소셜 로그인(code 값을 그대로 회원 번호로 씀)은 개발에서만. 배포에서 켜면 남의 계정으로 로그인할 수 있음 (H-4 검토)
MOCK_LOGIN_ENABLED = APP_ENV != "production"
# 지금 받는 소셜 로그인 제공자 (12-10 결정: 카카오)
SOCIAL_PROVIDERS = ("kakao",)

# 화면 템플릿과 정적 파일 위치 (공통규칙 4.1)
FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "assets"
