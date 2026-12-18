"""가짜 데이터로 화면별 데이터 조회 횟수를 비교해요."""
import pytest
from sqlalchemy import event, text


@pytest.fixture
def speed_client(guest_client, db_session):
    with db_session() as db:
        db.execute(text("INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, functional_check_status, verification_status, product_version) VALUES (1,'speed1','테스트 토너','가짜 브랜드','toner','정제수','unconfirmed','verified','test'), (2,'speed2','테스트 크림','가짜 브랜드','lotion/cream','정제수','unconfirmed','verified','test'), (3,'speed3','새 토너','가짜 브랜드','toner','정제수','unconfirmed','verified','test')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (1,'정제수')"))
        for pid in (1, 2, 3):
            db.execute(text("INSERT INTO product_ingredient VALUES (:pid,1,'정제수',1,'mapped')"), {'pid': pid})
        db.commit()
    for pid in (1, 2):
        assert guest_client.post('/api/vanity', json={'product_id': pid, 'routine_types': ['main']}).status_code == 201
    return guest_client


@pytest.mark.parametrize('method,url,data', [
    ('get','/home',None), ('get','/explore',None), ('get','/vanity',None),
    ('get','/analysis',None), ('get','/ingredients',None),
    ('post','/analysis/routine',{'routine_type':'main'}),
    ('post','/compare',{'base_product_id':1,'product_ids':2}),
    ('post','/analysis/replace',{'routine_type':'main','category':'toner','new_product_id':3}),
])
def test_page_query_counts(speed_client, db_session, method, url, data):
    with db_session() as db:
        engine = db.get_bind()
    statements = []
    def record(_conn, _cursor, statement, _params, _context, _many):
        statements.append(statement)
    event.listen(engine,'before_cursor_execute',record)
    try:
        response = speed_client.request(method,url,data=data,follow_redirects=False)
    finally:
        event.remove(engine,'before_cursor_execute',record)
    assert response.status_code in (200,303)
    reference_reads = sum('SELECT standard_name, aliases FROM ingredient' in q for q in statements)
    print(f'{url}: 조회 {len(statements)}번, 전체 성분 사전 {reference_reads}번')
    assert reference_reads <= 1
