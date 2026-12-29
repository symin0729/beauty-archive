"""profile 기능의 화면 주소 (공통규칙 3.2, API 명세서 5장).

- `GET /`               S-00 시작 화면. 이미 시작한 사람(쿠키 있음)은 `/home`으로 보낸다.
                        `?intro=1`이면 쿠키가 있어도 시작 화면을 보여 준다 (발표 시연용, 2026-12-21).
- `POST /start`         동의 확인 → 비회원 사용자·쿠키 만들기 → `/home`으로 이동.
                        이미 시작한 사람이면 새로 만들지 않고 지금 계정 그대로 `/home`으로 간다.
- `GET /profile`        S-00-1 프로필 입력·수정 화면.
- `POST /profile`       저장 → `/vanity`로 이동. 빠진 값이 있으면 같은 화면에 안내 문구.
- `POST /profile/reset` 초기화 → `/profile`로 이동.
- `GET /privacy`        S-00-2 개인정보 처리방침. 동의 전에도 열린다.
- `POST /me/delete`     내 정보 전체 지우기. 먼저 확인 화면, `confirmed=yes`면 지우고 `/`로 이동.
"""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from backend.common.auth import (
    GUEST_COOKIE,
    GUEST_COOKIE_MAX_AGE,
    MEMBER_COOKIE,
    get_current_user_id,
    get_current_user_info,
    require_member_user_id,
    require_user_id,
)
from backend.common.db import get_db
from backend.common.templates import render
from backend.config import APP_ENV, FRONTEND_DIR, PRIVACY_CONTACT, TERMS_VERSION
from backend.features.analysis import service as analysis_service
from backend.features.profile import service
from backend.features.vanity import service as vanity_service

router = APIRouter(include_in_schema=False)

START_TEMPLATE = "features/profile/start.html"
PROFILE_TEMPLATE = "features/profile/profile.html"
CONFIRM_TEMPLATE = "common/components/confirm.html"
PRIVACY_TEMPLATE = "features/profile/privacy.html"


def _render(request: Request, template: str, context: dict, status_code: int = 200) -> Response:
    return render(request, template, context, status_code)


# ── S-00 시작 ──────────────────────────────────────────────


def _start_page(request: Request, errors: dict[str, str], status_code: int = 200) -> Response:
    """시작 화면. 템플릿에는 `errors`만 넘긴다 (API 명세서 5-2)."""
    if (FRONTEND_DIR / START_TEMPLATE).exists():
        return _render(request, START_TEMPLATE, {"errors": errors}, status_code)
    # H의 start.html이 아직 없을 때만 쓰는 임시 화면 (동작 확인용)
    notes = "".join(f"<p>{message}</p>" for message in errors.values())
    return HTMLResponse(
        "<p>시작 화면(start.html)은 아직 만들어지지 않았어요. 동작 확인용 임시 화면이에요.</p>"
        f"{notes}"
        '<form method="post" action="/start">'
        '<label><input type="checkbox" name="agree_terms" value="on"> [필수] 정보 수집·이용에 동의해요</label><br>'
        '<label><input type="checkbox" name="age_confirmed" value="on"> [필수] 만 14세 이상이에요</label><br>'
        '<label><input type="checkbox" name="skin_condition_agreed" value="on"> [선택] 피부 상태 정보 수집·이용 동의</label><br>'
        "<button>동의하고 시작하기</button></form>",
        status_code=status_code,
    )


@router.get("/")
def start_page(
    request: Request,
    intro: str | None = None,
    user_id: int | None = Depends(get_current_user_id),
) -> Response:
    # intro=1: 이미 시작한 사람도 소개·동의 화면을 다시 본다 (발표 시연용). 계정은 바뀌지 않는다.
    if user_id is not None and intro != "1":
        return RedirectResponse("/home", status_code=303)  # 다시 온 사람은 홈 (H-6)
    return _start_page(request, errors={})


@router.post("/start")
def start(
    request: Request,
    agree_terms: str | None = Form(None),
    age_confirmed: str | None = Form(None),
    skin_condition_agreed: str | None = Form(None),
    db: Session = Depends(get_db),
) -> Response:
    errors = service.check_start(agree_terms == "on", age_confirmed == "on")
    if errors:
        # 체크가 빠지면 같은 화면에 안내 문구 (API 명세서 5-1)
        return _start_page(request, errors, status_code=422)

    # 이미 동의하고 시작한 사람(비회원·회원)은 새 비회원을 만들지 않는다.
    # 새로 만들면 쿠키가 바뀌어 담아 둔 화장대가 사라진 것처럼 보인다 (2026-12-21).
    current_uid = get_current_user_id(request, db)
    if current_uid is not None:
        if skin_condition_agreed == "on":
            service.update_skin_condition_consent(db, current_uid, True)
        return RedirectResponse("/home", status_code=303)

    token = service.create_guest(db, skin_condition_agreed=(skin_condition_agreed == "on"))
    response = RedirectResponse("/home", status_code=303)  # 동의 후 홈 (H-6). 프로필 저장 후는 /vanity 그대로
    response.set_cookie(
        GUEST_COOKIE,
        token,
        max_age=GUEST_COOKIE_MAX_AGE,
        httponly=True,  # 자바스크립트가 읽지 못하게
        samesite="lax",
        secure=APP_ENV == "production",  # 배포(https)에서만 secure. 개발(http)에서는 끔
    )
    return response


def _is_safe_internal_url(url: str | None) -> bool:
    """오픈 리다이렉트 방지: 내부 상대 경로만 허용."""
    if not url:
        return False
    return url.startswith("/") and not url.startswith("//") and not url.startswith("/\\")


# ── S-00-2 개인정보 처리방침 ─────────────────────────────


@router.get("/privacy")
def privacy_page(request: Request) -> Response:
    """동의 전에도 볼 수 있다 (사용자가 없어도 시작 화면으로 보내지 않음, API 명세서 5장).

    본문(화면설계서 2-6-1 ①~④)은 템플릿에 그대로 쓴다. 여기서는 바뀔 수 있는 값만 넘긴다.
    """
    raw_back = request.query_params.get("back_url")
    from_param = request.query_params.get("from")
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "start":
        back_url = "/"
    elif from_param == "profile":
        back_url = "/profile"
    elif from_param == "me":
        back_url = "/me"
    elif from_param and _is_safe_internal_url(from_param):
        back_url = from_param
    else:
        back_url = "/me"
    context = {"terms_version": TERMS_VERSION, "contact": PRIVACY_CONTACT, "back_url": back_url}
    return _render(request, PRIVACY_TEMPLATE, context)


# ── S-00-1 프로필 ──────────────────────────────────────────


@router.get("/notifications")
def notifications_page(request: Request) -> Response:
    """알림 센터 화면."""
    return _render(request, "features/profile/notifications.html", {})


@router.get("/diary")
@router.get("/archive")
def diary_page(request: Request, db: Session = Depends(get_db)) -> Response:
    """뷰티 다이어리 화면 (아카이브 탭)."""
    user_info = get_current_user_info(request, db)
    if user_info is None:
        return RedirectResponse("/", status_code=303)
    user_id = user_info["user_id"]
    user_type = user_info["user_type"]
    profile = service.get_profile(db, user_id)
    vanity = vanity_service.get_vanity(db, user_id)
    vanity_products = vanity.get("owned_items", [])
    today_record = service.get_today_diary_record(db, user_id)
    skin_condition_consent = service.get_skin_condition_consent(db, user_id)
    return _render(
        request,
        "features/profile/diary.html",
        {
            "profile": profile,
            "vanity_products": vanity_products,
            "today_record": today_record,
            "skin_condition_consent": skin_condition_consent,
            "user_id": user_id,
            "user_type": user_type,
        },
    )


@router.get("/me")
def my_info_page(request: Request, db: Session = Depends(get_db)) -> Response:
    """내 정보 메뉴. 프로필 입력은 하위 화면 /profile에서 한다."""
    user_info = get_current_user_info(request, db)
    if user_info is None:
        return RedirectResponse("/", status_code=303)
    user_id = user_info["user_id"]
    user_type = user_info["user_type"]
    return _render(
        request,
        "features/profile/me.html",
        {
            "profile": service.get_profile(db, user_id),
            "options": service.get_options(db),
            "user_type": user_type,
            "recent_records": analysis_service.list_history(db, user_id)[:5],
        },
    )


def _profile_page(
    request: Request, db: Session, profile: dict, errors: dict[str, str], status_code: int = 200
) -> Response:
    """프로필 화면. 4-12 응답 펼침 + options(4-15) + errors (API 명세서 5-2)."""
    context = {**profile, "options": service.get_options(db), "errors": errors}
    return _render(request, PROFILE_TEMPLATE, context, status_code)


@router.get("/profile")
def profile_page(request: Request, db: Session = Depends(get_db)) -> Response:
    user_info = get_current_user_info(request, db)
    if user_info is None:
        return RedirectResponse("/", status_code=303)
    if user_info["user_type"] != "member":
        return RedirectResponse("/auth/login-guide?return_to=/profile", status_code=303)
    return _profile_page(request, db, service.get_profile(db, user_info["user_id"]), errors={})


@router.post("/profile")
def save_profile(
    request: Request,
    nickname: str | None = Form(None),
    skin_type: str | None = Form(None),
    sensitivity: str | None = Form(None),
    skin_concerns_agreed: str | None = Form(None),
    skin_concerns: list[str] = Form([]),
    skin_concerns_other: str | None = Form(None),
    user_id: int = Depends(require_member_user_id),
    db: Session = Depends(get_db),
) -> Response:
    data = {
        "nickname": nickname,
        "skin_type": skin_type,
        "sensitivity": sensitivity,
        "skin_concerns_agreed": skin_concerns_agreed == "on",
        "skin_concerns": skin_concerns,
        "skin_concerns_other": skin_concerns_other,
    }
    clean, errors = service.check_profile(db, data)
    if errors:
        # 사용자가 고른 값을 그대로 다시 보여 주고, 빠진 칸 아래에 문구 (API 명세서 5-1)
        shown = {**data, "updated_at": service.get_profile(db, user_id)["updated_at"]}
        return _profile_page(request, db, shown, errors, status_code=422)
    service.save_profile(db, user_id, clean)
    return RedirectResponse("/vanity", status_code=303)


@router.post("/profile/reset")
def reset_profile(user_id: int = Depends(require_member_user_id), db: Session = Depends(get_db)) -> Response:
    service.reset_profile(db, user_id)
    return RedirectResponse("/profile", status_code=303)


# ── 4-22 내 정보 전체 지우기 ──────────────────────────────


@router.post("/me/delete")
def delete_me(
    request: Request,
    confirmed: str | None = Form(None),
    return_to: str = Form("/profile"),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    if confirmed != "yes":
        # 확인 화면은 아무것도 바꾸지 않는다 (API 명세서 5장). 넘기는 값: API 명세서 5-2 확인 화면
        context = {
            "message": service.delete_me_message(db, user_id),
            "action": "/me/delete",
            "confirm_label": "모두 지우기",
            "hidden": [{"name": "confirmed", "value": "yes"}],
            "cancel_url": return_to if return_to in ("/me", "/profile") else "/profile",
        }
        return _render(request, CONFIRM_TEMPLATE, context)
    service.delete_me(db, user_id)
    response = RedirectResponse("/", status_code=303)
    response.headers["Clear-Site-Data"] = '"storage"'
    response.delete_cookie(GUEST_COOKIE)
    response.delete_cookie(MEMBER_COOKIE)
    return response
