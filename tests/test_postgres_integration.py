"""CI의 빈 PostgreSQL에서 적재·런타임 권한·실제 API 저장을 검사해요.

TEST_POSTGRES_URL이 없으면 건너뛰어요. 실제 Supabase/운영 DB는 절대 사용하지 않아요.
"""
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from backend.common.db import get_db
from data.scripts.postgres_db import PreparationError, run
from main import app

ROOT = Path(__file__).resolve().parents[1]


def test_postgres_init_refresh_and_guest_flow():
    raw = os.getenv('TEST_POSTGRES_URL')
    if not raw:
        pytest.skip('격리된 PostgreSQL 테스트 주소가 없어요.')
    url = make_url(raw)
    assert url.host in {'localhost', '127.0.0.1'} and url.database == 'beauty_archive_test'
    assert not url.query, '테스트 주소의 추가 연결 옵션은 허용하지 않아요.'
    # CI의 격리된 로컬 DB는 TLS 없이 검사하고 운영 TLS 강제는 별도 단위 검사해요.
    engine = create_engine(url.set(drivername='postgresql+psycopg'), connect_args={'prepare_threshold': None}, hide_parameters=True)
    runtime = None
    try:
        counts, size = run(engine, 'init', ROOT / 'data/seed')
        assert counts['product'] > 0 and size > 0
        with pytest.raises(PreparationError):
            run(engine, 'init', ROOT / 'data/seed')
        with engine.begin() as conn:
            conn.execute(text("CREATE ROLE ba_test_runtime LOGIN PASSWORD 'local-test-only'"))
            products = conn.execute(text("SELECT DISTINCT ON (category) product_id, category FROM product WHERE category IN ('toner', 'lotion/cream') ORDER BY category, product_id")).all()
        assert len(products) == 2
        run(engine, 'grant-runtime', ROOT / 'data/seed', 'ba_test_runtime')
        runtime = create_engine(url.set(drivername='postgresql+psycopg', username='ba_test_runtime', password='local-test-only'), connect_args={'prepare_threshold': None}, hide_parameters=True)

        def test_db():
            with Session(runtime) as db:
                yield db

        previous = dict(app.dependency_overrides)
        app.dependency_overrides[get_db] = test_db
        try:
            with TestClient(app) as client:
                assert client.post('/start', data={'agree_terms': 'on', 'age_confirmed': 'on'}, follow_redirects=False).status_code == 303
                assert client.get('/home').status_code == 200
                assert client.get('/search?purpose=explore').status_code == 200
                assert client.get('/ingredients?q=water').status_code == 200
                for pid, _ in products:
                    assert client.get(f'/products/{pid}').status_code == 200
                    assert client.post('/api/vanity', json={'product_id': pid}).status_code == 201
                    assert client.post('/api/routines/main/items', json={'product_id': pid}).status_code == 201
                analysis = client.post('/api/analysis/routine', json={'routine_type': 'main'})
                assert analysis.status_code == 200, analysis.text
                aid = analysis.json()['analysis_id']
                comparison = client.post('/api/compare', json={'base_product_id': products[0][0], 'product_ids': [products[1][0]]})
                assert comparison.status_code == 201, comparison.text
                cid = comparison.json()['comparison_id']
                with TestClient(app) as other:
                    assert other.post('/start', data={'agree_terms': 'on', 'age_confirmed': 'on'}, follow_redirects=False).status_code == 303
                    assert other.get(f'/api/analysis/{aid}').status_code == 404
                before, _ = run(engine, 'check', ROOT / 'data/seed')
                after, _ = run(engine, 'refresh', ROOT / 'data/seed')
                assert all(before[table] == after[table] for table in before)
                assert client.get(f'/api/analysis/{aid}').json() == analysis.json()
                assert client.get(f'/api/compare/{cid}').json() == comparison.json()
                assert client.delete('/api/me').status_code == 204
                with engine.connect() as conn:
                    assert conn.execute(text('SELECT count(*) FROM user_vanity_product')).scalar_one() == 0
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(previous)
    finally:
        if runtime is not None:
            runtime.dispose()
        engine.dispose()
