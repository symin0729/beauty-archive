"""Beauty Archive 서버 시작점.

여기에는 라우터 등록, `/static` 연결, 오류 처리 등록만 둔다 (공통규칙 3.1).
실행: uvicorn main:app --reload  →  http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.common.errors import register_error_handlers
from backend.config import BASE_DIR, DEV_PREVIEW_ENABLED, STATIC_DIR
from backend.features.analysis import pages as analysis_pages
from backend.features.analysis import routes as analysis_routes
from backend.features.auth import pages as auth_pages
from backend.features.chatbot import routes as chatbot_routes
from backend.features.ingredients import pages as ingredients_pages
from backend.features.ingredients import routes as ingredients_routes
from backend.features.products import pages as products_pages
from backend.features.products import routes as products_routes
from backend.features.profile import pages as profile_pages
from backend.features.profile import routes as profile_routes
from backend.features.vanity import pages as vanity_pages
from backend.features.vanity import routes as vanity_routes

app = FastAPI(title="Beauty Archive")

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
if (BASE_DIR / "public").exists():
    app.mount("/public", StaticFiles(directory=str(BASE_DIR / "public")), name="public")
register_error_handlers(app)

# 기능 라우터
app.include_router(profile_routes.router)  # 4-12~4-15 /api/profile
app.include_router(profile_routes.me_router)  # 4-22 /api/me
app.include_router(profile_routes.diary_router)  # /api/diary (아카이브 다이어리)
app.include_router(profile_pages.router)  # S-00 시작, S-00-1 프로필
app.include_router(products_routes.router)  # 4-1·4-2 /api/products
app.include_router(products_pages.router)  # /search (화장대 추가·비교 담기·교체)
app.include_router(vanity_routes.router)  # 4-3~4-5·4-20 /api/vanity
app.include_router(vanity_routes.routines_router)  # 4-6·4-7 /api/routines
app.include_router(vanity_pages.router)  # /vanity, /vanity/add, /vanity/delete, /routines/...
app.include_router(analysis_pages.router)  # 루틴 분석·비교 실행 → 저장된 결과 화면
app.include_router(analysis_routes.router)
app.include_router(ingredients_routes.router)  # 4-23·4-24 /api/ingredients (Should S9)
app.include_router(ingredients_pages.router)  # /ingredients, /ingredients/{id} (Should S9, H-8)
app.include_router(chatbot_routes.router)  # 이브 챗봇 /api/eve/chat, /api/health (planning/10)
app.include_router(auth_pages.router)  # /auth/login, /auth/callback, /auth/login-guide, /auth/logout

# 개발용 화면 미리보기: 가짜 데이터로 템플릿 보기 (배포에서는 꺼짐)
if DEV_PREVIEW_ENABLED:
    from backend.dev import preview as dev_preview

    app.include_router(dev_preview.router)

# 기능 라우터는 기능을 만들 때 위 include_router 줄들처럼 추가한다.
