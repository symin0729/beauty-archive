"""미등록 제품 등록 요청 플로우 테스트 (Screen 1, Screen 2, Screen 3)."""

from sqlalchemy import text


def test_search_empty_state_shows_request_cta(guest_client, db_session):
    """Screen 1: 검색 결과가 0건일 때 제품 등록 요청 CTA 버튼과 올바른 링크가 노출되는지 검증."""
    res = guest_client.get("/search?purpose=explore&q=없는화장품이름XYZ&category=toner")
    assert res.status_code == 200
    html = res.text

    # 빈 상태 문구 및 CTA 버튼
    assert "찾으시는 제품이 없나요?" in html
    assert "다른 검색어나 카테고리를 확인해 보세요." in html
    assert "+ 제품 등록 요청하기" in html
    assert "/products/request" in html
    assert "q=%EC%97%86%EB%8A%94%ED%99%94%EC%9E%A5%ED%92%88%EC%9D%B4%EB%A6%84XYZ" in html
    assert "category=toner" in html


def test_product_request_page_renders_with_prefill(guest_client):
    """Screen 2: 제품 등록 요청 폼 화면 렌더링 및 쿼리 파라미터 사전 입력 검증."""
    res = guest_client.get("/products/request?q=%EB%9D%BC%EC%9A%B4%EB%93%9C%EB%9E%A9%20%EB%8F%85%EB%8F%84%20%ED%86%A0%EB%84%88&category=toner&back_url=%2Fsearch%3Fpurpose%3Dexplore")
    assert res.status_code == 200
    html = res.text

    assert "제품 등록 요청" in html
    assert "브랜드명" in html
    assert "제품명" in html
    assert "제품 카테고리" in html
    assert "제품 정보 URL" in html
    assert "추가 의견" in html
    assert "라운드랩 독도 토너" in html
    assert 'value="toner"' in html
    assert "checked" in html
    assert "제품 등록 요청하기" in html


def test_api_product_registration_request_validation_and_creation(guest_client, db_session):
    """API: POST /api/products/request 유효성 검사 및 DB 저장 검증."""
    # 1. 필수 항목 누락 시 실패 (브랜드명 누락)
    res_err1 = guest_client.post(
        "/api/products/request",
        json={
            "brand": "",
            "product_name": "독도 토너",
            "category": "toner",
        },
    )
    assert res_err1.status_code == 422
    assert res_err1.json()["error"]["code"] == "INVALID_REQUEST"

    # 2. 유효하지 않은 카테고리 시 실패
    res_err2 = guest_client.post(
        "/api/products/request",
        json={
            "brand": "라운드랩",
            "product_name": "독도 토너",
            "category": "invalid_category",
        },
    )
    assert res_err2.status_code == 422

    # 3. 유효하지 않은 URL 형식 시 실패
    res_err3 = guest_client.post(
        "/api/products/request",
        json={
            "brand": "라운드랩",
            "product_name": "독도 토너",
            "category": "toner",
            "product_url": "ftp://bad-url",
        },
    )
    assert res_err3.status_code == 422

    # 4. 정상 등록 요청 성공
    res_ok = guest_client.post(
        "/api/products/request",
        json={
            "brand": "라운드랩",
            "product_name": "1025 독도 토너",
            "category": "toner",
            "product_url": "https://roundlab.co.kr/product/dokdo-toner",
            "comment": "용량 200ml 제품이에요.",
        },
    )
    assert res_ok.status_code == 200
    data = res_ok.json()
    assert data["brand"] == "라운드랩"
    assert data["product_name"] == "1025 독도 토너"
    assert data["category"] == "toner"
    assert data["status"] == "pending"
    assert data["request_id"] > 0

    # DB에 실제로 저장되었는지 확인
    with db_session() as db:
        row = db.execute(
            text("SELECT brand, product_name, category, product_url, comment, status FROM product_registration_request WHERE request_id = :id"),
            {"id": data["request_id"]},
        ).mappings().first()
        assert row is not None
        assert row["brand"] == "라운드랩"
        assert row["product_name"] == "1025 독도 토너"
        assert row["category"] == "toner"
        assert row["product_url"] == "https://roundlab.co.kr/product/dokdo-toner"
        assert row["comment"] == "용량 200ml 제품이에요."
        assert row["status"] == "pending"


def test_product_request_complete_page_renders_submitted_data(guest_client, db_session):
    """Screen 3: 등록 요청 완료 화면이 실제 제출된 데이터를 정확하게 보여주는지 검증."""
    # 1. 먼저 요청 제출
    res_post = guest_client.post(
        "/api/products/request",
        json={
            "brand": "토리든",
            "product_name": "다이브인 저분자 히알루론산 세럼",
            "category": "ampoule",
            "product_url": "https://torriden.com/product/serum",
        },
    )
    assert res_post.status_code == 200
    req_id = res_post.json()["request_id"]

    # 2. 완료 페이지 조회
    res_complete = guest_client.get(f"/products/request/complete?request_id={req_id}&back_url=%2Fsearch%3Fpurpose%3Dexplore")
    assert res_complete.status_code == 200
    html = res_complete.text

    assert "제품 등록 요청이 접수되었어요!" in html
    assert "소중한 요청 감사해요." in html
    assert "토리든" in html
    assert "다이브인 저분자 히알루론산 세럼" in html
    assert "앰플" in html  # category label for 'ampoule'
    assert "탐색으로 돌아가기" in html
    assert "/search?purpose=explore" in html


def test_search_results_exist_does_not_show_request_cta(guest_client, db_session):
    """검색 결과가 있을 때는 제품 등록 요청 CTA가 노출되지 않아야 함."""
    with db_session() as db:
        db.execute(text("INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (1, '식약처', 'mfds_notice')"))
        db.execute(text("""
            INSERT INTO product (product_id, goods_no, product_name, brand, category, verification_status, functional_check_status, product_version)
            VALUES (1, 'g1', '독도 토너', '라운드랩', 'toner', 'verified', 'registered', 'v1')
        """))
        db.commit()
    res = guest_client.get("/search?purpose=explore&q=독도")
    assert res.status_code == 200
    html = res.text
    assert "btn-product-request-cta" not in html
    assert '<div class="empty-state empty-state-search">' not in html


def test_product_request_optional_fields_empty(guest_client, db_session):
    """선택 필드(URL, 추가의견)가 빈칸이어도 성공적으로 등록 요청 가능."""
    res_post = guest_client.post(
        "/api/products/request",
        json={
            "brand": "아누아",
            "product_name": "어성초 77 진정 토너",
            "category": "toner",
            "product_url": None,
            "comment": None,
        },
    )
    assert res_post.status_code == 200
    data = res_post.json()
    assert data["brand"] == "아누아"
    assert data["product_name"] == "어성초 77 진정 토너"
    assert data["product_url"] is None
    assert data["comment"] is None


def test_member_client_product_request_submission(member_client, db_session):
    """로그인 회원도 제품 등록 요청 플로우를 정상적으로 이용 가능."""
    res_post = member_client.post(
        "/api/products/request",
        json={
            "brand": "스킨푸드",
            "product_name": "캐롯 카로틴 카밍 워터 패드",
            "category": "toner",
        },
    )
    assert res_post.status_code == 200
    req_id = res_post.json()["request_id"]

    res_comp = member_client.get(f"/products/request/complete?request_id={req_id}")
    assert res_comp.status_code == 200
    assert "스킨푸드" in res_comp.text
    assert "캐롯 카로틴 카밍 워터 패드" in res_comp.text


def test_form_post_product_request_fallback_and_redirect(guest_client, db_session):
    """HTML 폼 POST 제출(fallback) 시 303 리다이렉트 및 완료 화면 정상 표시 검증."""
    res = guest_client.post(
        "/products/request",
        data={
            "brand": "마녀공장",
            "product_name": "퓨어 클렌징 오일",
            "category": "cleanser",
            "product_url": "https://manyo.co.kr/cleansing",
            "comment": "클렌징 오일 200ml",
            "back_url": "/search?purpose=explore&q=마녀공장",
        },
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert "/products/request/complete" in res.headers["location"]
    assert "back_url=%2Fsearch%3Fpurpose%3Dexplore%26q%3D%EB%A7%88%EB%85%80%EA%B3%B5%EC%9E%A5" in res.headers["location"]

    # 리다이렉트 대상 GET 요청
    res_complete = guest_client.get(res.headers["location"])
    assert res_complete.status_code == 200
    assert "마녀공장" in res_complete.text
    assert "퓨어 클렌징 오일" in res_complete.text
    assert "클렌징" in res_complete.text


def test_product_request_back_url_open_redirect_prevention(guest_client):
    """외부 악성 도메인 open redirect 시도 시 내부 안전 기본 경로(/search?purpose=explore)로 fallback되는지 검증."""
    # Screen 2
    res2 = guest_client.get("/products/request?back_url=https://evil.com")
    assert res2.status_code == 200
    assert 'value="/search?purpose=explore"' in res2.text

    # Screen 3
    res3 = guest_client.get("/products/request/complete?back_url=//evil.com")
    assert res3.status_code == 200
    assert 'href="/search?purpose=explore"' in res3.text


