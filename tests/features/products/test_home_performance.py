"""홈에서 화면에 쓰지 않는 카탈로그를 조회하지 않는지 확인해요."""
from sqlalchemy import event


def test_empty_home_query_count(guest_client, db_session):
    with db_session() as db:
        engine = db.get_bind()
    queries = []

    def record(_conn, _cursor, statement, _params, _context, _many):
        queries.append(statement)

    event.listen(engine, 'before_cursor_execute', record)
    try:
        response = guest_client.get('/home')
    finally:
        event.remove(engine, 'before_cursor_execute', record)
    assert response.status_code == 200
    print(f'빈 화장대 홈 조회 횟수: {len(queries)}')
    assert len(queries) <= 3
