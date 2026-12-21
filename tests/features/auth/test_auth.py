"""회원·비회원 소셜 로그인 및 In-place Upgrade 검증 테스트.

- In-place Upgrade 시 user_id 유지 및 하위 데이터(화장대, 루틴, 동의) 보존 확인
- 기존 회원 로그인 시 비회원 데이터 병합 방지 및 기존 회원 데이터 보존 확인
- safe_return_to를 통한 오픈 리다이렉트 방지 확인
- 로그인 안내 화면 및 로그아웃 동작 확인
"""

from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.common.auth import GUEST_COOKIE, MEMBER_COOKIE, hash_token
from backend.features.auth.service import safe_return_to
from main import app


def test_safe_return_to():
    assert safe_return_to("/profile") == "/profile"
    assert safe_return_to("/vanity") == "/vanity"
    assert safe_return_to("/analysis") == "/analysis"
    assert safe_return_to("/search?purpose=vanity") == "/search?purpose=vanity"
    assert safe_return_to("https://malicious.com") == "/home"
    assert safe_return_to("//malicious.com") == "/home"
    assert safe_return_to("javascript:alert(1)") == "/home"
    assert safe_return_to("") == "/home"
    assert safe_return_to("/home") == "/home"
    assert safe_return_to("/products/8") == "/products/8"


def test_login_guide_page(client):
    res = client.get("/auth/login-guide?return_to=/profile")
    assert res.status_code == 200
    assert "피부 프로필은 회원 전용 기능이에요" in res.text
    assert "/auth/login/kakao?return_to=/profile" in res.text
    assert "화장대로 돌아가기" in res.text
    assert 'href="/vanity" class="btn-back-vanity"' in res.text
    assert 'href="/profile"' not in res.text


def test_inplace_upgrade_preserves_id_and_data(client, db_session):
    # 1. 비회원 시작 및 화장대/루틴 데이터 생성
    res = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    assert res.status_code == 303
    guest_token = client.cookies[GUEST_COOKIE]

    with db_session() as db:
        user_row = db.execute(
            text("SELECT user_id, user_type, terms_agreed_at FROM app_user WHERE guest_token = :token"),
            {"token": hash_token(guest_token)},
        ).one()
        guest_user_id = user_row.user_id
        terms_agreed_at = user_row.terms_agreed_at

        # 가짜 제품 및 화장대 데이터 등록
        db.execute(
            text("INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) "
                 "VALUES (101, 'G101', '토너A', '브랜드A', 'toner', 'unconfirmed')")
        )
        db.execute(
            text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 101, '2026-12-12T10:00:00+09:00')"),
            {"u": guest_user_id},
        )
        db.execute(
            text("INSERT INTO user_routine_item (user_id, routine_type, category, product_id, added_at) VALUES (:u, 'main', 'toner', 101, '2026-12-12T10:00:00+09:00')"),
            {"u": guest_user_id},
        )
        db.commit()

    # 2. 소셜 로그인 콜백 (In-place Upgrade)
    upgrade_res = client.get("/auth/callback/kakao?code=kakao_new_user_123&return_to=/profile", follow_redirects=False)
    assert upgrade_res.status_code == 303
    assert upgrade_res.headers["location"] == "/profile"

    # 쿠키 검증: ba_member 발급, ba_guest 삭제
    assert MEMBER_COOKIE in upgrade_res.cookies
    assert upgrade_res.cookies.get(GUEST_COOKIE) is None

    # 3. DB 상태 검증: 레코드 In-place 승격, user_id 동일, 하위 데이터 온전성
    with db_session() as db:
        updated_user = db.execute(
            text("SELECT user_id, user_type, guest_token, social_provider, social_user_id, terms_agreed_at FROM app_user WHERE user_id = :u"),
            {"u": guest_user_id},
        ).one()
        assert updated_user.user_id == guest_user_id
        assert updated_user.user_type == "member"
        assert updated_user.guest_token is None
        assert updated_user.social_provider == "kakao"
        assert updated_user.social_user_id == "kakao_new_user_123"
        assert updated_user.terms_agreed_at == terms_agreed_at

        # 화장대 및 루틴 항목 그대로 유지
        vanity_count = db.execute(
            text("SELECT COUNT(*) FROM user_vanity_product WHERE user_id = :u"),
            {"u": guest_user_id},
        ).scalar_one()
        assert vanity_count == 1

        routine_count = db.execute(
            text("SELECT COUNT(*) FROM user_routine_item WHERE user_id = :u"),
            {"u": guest_user_id},
        ).scalar_one()
        assert routine_count == 1

    # 4. 이제 승격된 회원 계정으로 프로필 작성 가능
    profile_res = client.put(
        "/api/profile",
        json={"skin_type": "dry", "sensitivity": "normal", "nickname": "승격회원"},
    )
    assert profile_res.status_code == 200
    assert profile_res.json()["nickname"] == "승격회원"


def test_existing_member_login_does_not_merge_guest_data(client, db_session):
    # 1. 기존 회원 미리 생성
    with db_session() as db:
        res = db.execute(
            text("INSERT INTO app_user (user_type, social_provider, social_user_id, terms_version, terms_agreed_at, created_at) "
                 "VALUES ('member', 'kakao', 'existing_social_1', '2026-12-10', '2026-12-12T00:00:00+09:00', '2026-12-12T00:00:00+09:00') RETURNING user_id")
        )
        existing_member_id = res.scalar_one()
        # 기존 회원의 화장대 데이터
        db.execute(text("INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) VALUES (201, 'G201', '크림B', '브랜드B', 'lotion/cream', 'unconfirmed')"))
        db.execute(
            text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 201, '2026-12-12T00:00:00+09:00')"),
            {"u": existing_member_id},
        )
        db.commit()

    # 2. 비회원이 방문하여 화장대에 제품을 담음
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    guest_token = client.cookies[GUEST_COOKIE]
    with db_session() as db:
        guest_user_id = db.execute(
            text("SELECT user_id FROM app_user WHERE guest_token = :token"),
            {"token": hash_token(guest_token)},
        ).scalar_one()
        db.execute(text("INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) VALUES (202, 'G202', '토너C', '브랜드C', 'toner', 'unconfirmed')"))
        db.execute(
            text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 202, '2026-12-12T11:00:00+09:00')"),
            {"u": guest_user_id},
        )
        db.commit()

    # 3. 비회원이 기존 회원 계정('existing_social_1')으로 로그인
    res = client.get("/auth/callback/kakao?code=existing_social_1&return_to=/vanity", follow_redirects=False)
    assert res.status_code == 303
    assert MEMBER_COOKIE in res.cookies

    # 4. 검증: 기존 회원의 화장대에는 기존 제품(201)만 존재하고 비회원 제품(202)과 합쳐지지 않음
    vanity_res = client.get("/api/vanity")
    assert vanity_res.status_code == 200
    vanity_data = vanity_res.json()
    assert vanity_data["vanity_count"] == 1
    assert vanity_data["other_products"][0]["items"][0]["product"]["product_id"] == 201


def test_logout(client):
    # 로그인 상태 만들기
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    client.get("/auth/callback/kakao?code=logout_user&return_to=/vanity", follow_redirects=False)

    # 로그아웃 요청
    res = client.post("/auth/logout", follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/"
    # 쿠키 만료(삭제) 헤더 확인
    set_cookie_header = res.headers.get("set-cookie", "")
    assert "ba_member" in set_cookie_header and "Max-Age=0" in set_cookie_header


# ── H-4 검토: 모의 로그인은 개발에서만, 제공자는 kakao만 ──────────


def test_unknown_provider_is_refused(client, db_session):
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    res = client.get("/auth/callback/anything?code=x", follow_redirects=False)
    assert res.status_code == 422
    assert MEMBER_COOKIE not in res.headers.get("set-cookie", "")
    with db_session() as db:
        assert db.execute(text("SELECT COUNT(*) FROM app_user WHERE user_type = 'member'")).scalar_one() == 0


def test_mock_login_is_off_in_production(client, db_session, monkeypatch):
    from backend.features.auth import pages

    monkeypatch.setattr(pages, "MOCK_LOGIN_ENABLED", False)
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    for url in ("/auth/login/kakao", "/auth/callback/kakao?code=someone"):
        res = client.get(url, follow_redirects=False)
        assert res.status_code == 422, url
        assert "준비 중" in res.text
        assert MEMBER_COOKIE not in res.headers.get("set-cookie", "")
    with db_session() as db:
        assert db.execute(text("SELECT COUNT(*) FROM app_user WHERE user_type = 'member'")).scalar_one() == 0


# ── H-4 검토: 배포에서는 AUTH_SECRET이 꼭 있어야 함 ───────────


def _import_auth(env_extra):
    import os
    import subprocess
    import sys

    env = {**os.environ, "DATABASE_URL": "postgresql+psycopg://test:test@localhost/test", **env_extra}
    return subprocess.run([sys.executable, "-c", "import backend.common.auth as a; print(len(a.AUTH_SECRET))"],
                          env=env, capture_output=True, text=True)


def test_production_without_secret_does_not_start():
    res = _import_auth({"APP_ENV": "production", "AUTH_SECRET": ""})
    assert res.returncode != 0 and "AUTH_SECRET" in res.stderr


def test_production_with_secret_starts():
    res = _import_auth({"APP_ENV": "production", "AUTH_SECRET": "x" * 64})
    assert res.returncode == 0


def test_dev_without_secret_uses_random_key():
    res = _import_auth({"APP_ENV": "dev", "AUTH_SECRET": ""})
    assert res.returncode == 0 and res.stdout.strip() == "64"


def test_old_default_secret_no_longer_works(member_client):
    import hashlib
    import hmac

    from backend.common.auth import MEMBER_COOKIE

    uid = int(member_client.cookies[MEMBER_COOKIE].split(":")[0])
    old = hmac.new(b"beauty-archive-auth-secret-key-2026", str(uid).encode(), hashlib.sha256).hexdigest()
    member_client.cookies.clear()
    member_client.cookies.set(MEMBER_COOKIE, f"{uid}:{old}")
    assert member_client.get("/api/profile").status_code == 401


# ── H-4 검토: 동의 체크 없이 소셜 로그인으로 회원을 만들지 않음 (정책 P1·P2) ──


def test_social_login_without_consent_makes_no_member(client, db_session):
    res = client.get("/auth/callback/kakao?code=new_person", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/"
    assert MEMBER_COOKIE not in res.headers.get("set-cookie", "")
    with db_session() as db:
        assert db.execute(text("SELECT COUNT(*) FROM app_user")).scalar_one() == 0


def test_existing_member_can_login_without_guest(client, db_session):
    """이미 가입한 회원은 다른 브라우저(비회원 쿠키 없음)에서도 로그인된다."""
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    client.get("/auth/callback/kakao?code=returning", follow_redirects=False)
    client.cookies.clear()
    res = client.get("/auth/callback/kakao?code=returning&return_to=/vanity", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/vanity"
    assert MEMBER_COOKIE in res.headers["set-cookie"]
