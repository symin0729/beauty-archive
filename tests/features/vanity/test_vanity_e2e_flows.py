"""내 화장대 UI 개편 및 End-to-End 플로우 테스트 (11.svg ~ 17.svg).

- Flow A: 보유 제품 관리 (목록, 상세 보기, 메타데이터 수정 및 저장)
- Flow B: 다중 제품 등록 (검색, 선택 트레이, 확인 바텀시트, 일괄 등록)
- Flow C: 루틴 관리 (아침/저녁 루틴 슬롯, 제품 변경, 제품 삭제)
- Flow D: 기존 보유 제품을 루틴에 추가 (중복 레코드 생성 없이 슬롯 채우기)
- 단일 진실 공급원(Single Source of Truth) 불변식 검증
"""

import pytest
from html.parser import HTMLParser
from sqlalchemy import text


@pytest.mark.parametrize("routines", [["day"], ["night"], ["day", "night", "sub1"], ["sub1"]])
def test_ac19_note_save_preserves_existing_routine_assignments(guest_client, vanity_catalog, routines):
    """QA-01: 화면에 표시된 배정 그대로 메모만 저장해도 기존 루틴이 유지돼요."""
    assert guest_client.post('/api/vanity', json={'product_id': 2, 'routine_types': routines}).status_code == 201

    class CheckedInputs(HTMLParser):
        def __init__(self):
            super().__init__()
            self.values = {}

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == 'input' and attrs.get('type') == 'checkbox' and 'checked' in attrs:
                self.values[attrs.get('name')] = attrs.get('value', 'on')

    form = CheckedInputs()
    form.feed(guest_client.get('/vanity/products/2').text)
    assert ('is_morning' in form.values) == ('day' in routines)
    assert ('is_night' in form.values) == ('night' in routines)
    response = guest_client.post('/vanity/products/2/update', data={**form.values, 'user_notes': 'QA 저장 확인', 'rating': 4})
    assert response.status_code == 200
    item = guest_client.get('/api/vanity').json()['owned_items'][0]
    assert set(item['routine_types']) == set(routines)
    assert item['user_notes'] == 'QA 저장 확인' and item['rating'] == 4


def test_ac19_legacy_main_assignment_is_not_duplicated_on_save(guest_client, vanity_catalog, db_session):
    """예전 main 루틴도 아침으로 표시하고 두 번 저장해도 중복되지 않아요."""
    guest_client.post('/api/vanity', json={'product_id': 2})
    with db_session() as db:
        uid = db.execute(text('SELECT user_id FROM app_user')).scalar_one()
        db.execute(text("INSERT INTO user_routine_item VALUES (:uid,'main','toner',2,'now')"), {'uid': uid})
        db.commit()
    assert 'name="is_morning" value="1" checked' in guest_client.get('/vanity/products/2').text
    for _ in range(2):
        assert guest_client.post('/vanity/products/2/update', data={'is_morning': '1', 'user_notes': '이전 루틴 유지'}).status_code == 200
    body = guest_client.get('/api/vanity').json()
    day = next(r for r in body['routines'] if r['routine_type'] == 'day')
    assert day['count'] == 1


@pytest.fixture
def vanity_catalog(db_session):
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, clean_name, brand, category, volume, price, functional_check_status) VALUES "
            "(1, 'G1', '소나무 진정 시카 클렌저', '소나무 진정 시카 클렌저', '라운드랩', 'cleanser', '150ml', 15000, 'unconfirmed'), "
            "(2, 'G2', '독도 토너', '독도 토너', '라운드랩', 'toner', '200ml', 18000, 'unconfirmed'), "
            "(3, 'G3', '자작나무 수분 패드 토너', '자작나무 수분 패드 토너', '라운드랩', 'toner', '80매', 22000, 'unconfirmed'), "
            "(4, 'G4', '비타C 잡티 세럼 앰플', '비타C 잡티 세럼 앰플', '구달', 'ampoule', '30ml', 24000, 'unconfirmed'), "
            "(5, 'G5', '마데카소사이드 수분 크림', '마데카소사이드 수분 크림', '닥터지', 'lotion/cream', '70ml', 28000, 'unconfirmed'), "
            "(6, 'G6', '자작나무 수분 선크림', '자작나무 수분 선크림', '라운드랩', 'suncare', '50ml', 25000, 'unconfirmed')"
        ))
        db.commit()


# ── Flow A: 보유 제품 관리 (11.svg, 12.svg) ──────────────────────────


def test_flow_a_product_detail_and_update(guest_client, vanity_catalog):
    # 1. 제품을 화장대에 등록
    res = guest_client.post("/api/vanity", json={"product_id": 2, "routine_types": ["main"]})
    assert res.status_code == 201

    # 2. 화장대 화면(11.svg) 조회
    page = guest_client.get("/vanity")
    assert page.status_code == 200
    assert "독도 토너" in page.text
    assert "보유 제품" in page.text
    assert "내 루틴" in page.text

    # 3. 제품 상세 관리 화면(12.svg) 조회
    detail_page = guest_client.get("/vanity/products/2")
    assert detail_page.status_code == 200
    assert "독도 토너" in detail_page.text
    assert "나만의 사용 메모" in detail_page.text
    assert "만족도 평가" in detail_page.text
    assert "개봉일 및 유통기한" in detail_page.text
    assert "루틴 배정" in detail_page.text

    # 4. 제품 메타데이터 수정 (만족도 5점, 메모, 개봉일, 유통기한, 계절, 보관상태)
    update_res = guest_client.post("/vanity/products/2/update", data={
        "rating": 5,
        "user_notes": "민감할 때 닦토용으로 아주 좋아요.",
        "opened_at": "2026-12-01",
        "expiration_date": "2027-12-31",
        "season": "spring_summer",
        "is_stored": "0",
        "is_morning": "1",
        "is_night": "1",
    }, follow_redirects=False)
    assert update_res.status_code == 303
    assert "/vanity/products/2" in update_res.headers["location"]

    # 5. 수정된 데이터 반영 확인
    detail_data = guest_client.get("/vanity/products/2").text
    assert "민감할 때 닦토용으로 아주 좋아요." in detail_data
    assert "2027-12-31" in detail_data

    # API 레벨에서도 확인
    vanity_data = guest_client.get("/api/vanity").json()
    assert vanity_data["vanity_count"] == 1
    item = vanity_data["owned_items"][0]
    assert item["rating"] == 5
    assert item["user_notes"] == "민감할 때 닦토용으로 아주 좋아요."
    assert item["expiration_date"] == "2027-12-31"
    assert "day" in item["routine_types"] or "main" in item["routine_types"]
    assert "night" in item["routine_types"] or "sub1" in item["routine_types"]


# ── Flow B: 다중 제품 등록 (15.svg, 16.svg) ──────────────────────────


def test_flow_b_multi_product_batch_registration(guest_client, vanity_catalog):
    # 1. 다중 등록 엔드포인트 호출 (/api/vanity/batch)
    batch_payload = {
        "items": [
            {"product_id": 1, "routine_types": ["day"]},
            {"product_id": 2, "routine_types": ["day", "night"]},
            {"product_id": 4, "routine_types": ["night"]},
            {"product_id": 5, "routine_types": []},  # 루틴 미지정 등록
        ]
    }
    res = guest_client.post("/api/vanity/batch", json=batch_payload)
    assert res.status_code == 201
    data = res.json()
    assert len(data["items"]) == 4

    # 2. 화장대 보유 제품 수 및 루틴 배정 확인
    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 4

    # 아침 루틴(main)에는 클렌저(1), 토너(2) 등록됨
    morning = vanity["routines"][0]
    assert morning["steps"][0]["product"]["product_id"] == 1  # cleanser
    assert morning["steps"][1]["product"]["product_id"] == 2  # toner

    # 저녁 루틴(sub1)에는 토너(2), 앰플(4) 등록됨
    night = vanity["routines"][1]
    assert night["steps"][1]["product"]["product_id"] == 2  # toner
    assert night["steps"][2]["product"]["product_id"] == 4  # ampoule

    # 크림(5)은 미지정으로 등록됨
    cream_item = next(it for it in vanity["owned_items"] if it["product"]["product_id"] == 5)
    assert cream_item["status_code"] == "unassigned"


def test_flow_b_form_post_multi_add(guest_client, vanity_catalog):
    # HTML Form 기반 /vanity/add-multiple 테스트
    form_data = {
        "product_ids": ["1", "3", "6"],
        "routine_main_1": "1",
        "routine_main_3": "1",
        "routine_sub1_3": "1",
        "return_to": "/vanity"
    }
    res = guest_client.post("/vanity/add-multiple", data=form_data, follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/vanity"

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 3


# ── Flow C & D: 루틴 관리 및 기존 제품 배정 (17.svg) ─────────────────


def test_flow_c_and_d_routine_management(guest_client, vanity_catalog):
    # 1. 제품 2개 화장대에 등록 (루틴 없이)
    guest_client.post("/api/vanity", json={"product_id": 2, "routine_types": []})
    guest_client.post("/api/vanity", json={"product_id": 3, "routine_types": []})

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 2
    assert vanity["routines"][0]["count"] == 0

    # 2. Flow D: 기존 보유 제품(2)을 아침 루틴(main)에 추가
    put_res = guest_client.post("/routines/main/add", data={"product_id": "2"}, follow_redirects=False)
    assert put_res.status_code == 303
    assert put_res.headers["location"] == "/vanity"

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["routines"][0]["count"] == 1
    assert vanity["routines"][0]["steps"][1]["product"]["product_id"] == 2
    # 화장대 제품 수는 여전히 2개 (중복 등록 없음)
    assert vanity["vanity_count"] == 2

    # 3. Flow C: 아침 루틴 토너 자리에 이미 제품(2)이 있을 때 복수 제품으로 다른 제품(3)을 함께 등록
    add_second_res = guest_client.post("/routines/main/add", data={"product_id": "3"}, follow_redirects=False)
    assert add_second_res.status_code == 303

    vanity = guest_client.get("/api/vanity").json()
    toner_step = vanity["routines"][0]["steps"][1]
    assert toner_step["count"] == 2
    assert [p["product_id"] for p in toner_step["products"]] == [2, 3]
    # 화장대 제품 수는 여전히 2개
    assert vanity["vanity_count"] == 2

    # 4. Flow C: 루틴에서 제품(3) 삭제 -> 제품(2)은 루틴에 유지됨
    remove_res = guest_client.post("/routines/main/3/remove", follow_redirects=False)
    assert remove_res.status_code == 303

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["routines"][0]["count"] == 1
    assert vanity["routines"][0]["steps"][1]["count"] == 1
    assert vanity["routines"][0]["steps"][1]["product"]["product_id"] == 2
    # 화장대에서는 삭제되지 않고 남아있어야 함 (Single Source of Truth)
    assert vanity["vanity_count"] == 2


# ── Flow E: 커스텀 루틴 및 서브2 관리 (Frame-7.svg, Frame8.svg) ─────────


def test_flow_e_custom_routine_and_sub2(guest_client, vanity_catalog):
    # 1. 화장대에 제품 등록 후 sub2 루틴에 제품(4) 배치
    guest_client.post("/api/vanity", json={"product_id": 4, "routine_types": ["sub2"]})

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 1
    # sub2 루틴 확인 (네 번째 루틴)
    sub2 = vanity["routines"][3]
    assert sub2["routine_type"] == "sub2"
    assert sub2["title"] == "추가 루틴 2" or sub2["title"] == "주말 진정"
    assert sub2["steps"][2]["product"]["product_id"] == 4  # ampoule

    # 2. sub2 루틴 웹 페이지 조회
    page = guest_client.get("/vanity?routine=sub2&tab=routine")
    assert page.status_code == 200
    assert "주말 진정" in page.text
    assert "비타C 잡티 세럼 앰플" in page.text
    assert "+ 루틴 추가" in page.text
    assert "전용 루틴" in page.text
    # 모달 초기 상태 숨김 및 aria-hidden 확인
    assert 'id="modal-create-routine"' in page.text
    assert 'aria-hidden="true"' in page.text
    assert 'id="modal-create-routine" class="create-routine-sheet-backdrop" role="dialog" aria-modal="true" aria-labelledby="create-routine-title" aria-hidden="true" hidden' in page.text


# ── Single Source of Truth 불변식 검증 ────────────────────────────────


def test_vanity_single_source_of_truth_delete(guest_client, vanity_catalog):
    # 제품 등록 후 루틴 양쪽에 배정
    guest_client.post("/api/vanity", json={"product_id": 2, "routine_types": ["day", "night"]})

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 1
    assert vanity["routines"][0]["count"] == 1
    assert vanity["routines"][1]["count"] == 1

    # 화장대에서 완전히 삭제
    del_res = guest_client.post("/api/vanity/delete", json={"product_ids": [2]})
    assert del_res.status_code == 200

    # 화장대와 모든 루틴에서 깨끗하게 제거됨
    vanity_after = guest_client.get("/api/vanity").json()
    assert vanity_after["vanity_count"] == 0
    assert vanity_after["routines"][0]["count"] == 0
    assert vanity_after["routines"][1]["count"] == 0
