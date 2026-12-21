"""QA-06 · AC-10: 새 분석의 출처 보존과 예전 기록의 출처 안내를 확인해요."""
import json
from sqlalchemy import text


def test_source_snapshot_and_legacy_link_do_not_rewrite_results(guest_client, db_session):
    with db_session() as db:
        db.execute(text("INSERT INTO evidence_source (source_id,source_name,source_type,source_url,accessed_at) VALUES (1,'QA 가짜 출처','brand_page','https://example.com/original','2026-12-01')"))
        db.execute(text("INSERT INTO product (product_id,goods_no,product_name,brand,category,functional_check_status,source_id) VALUES "
                        "(1,'qa1','QA 토너','QA','toner','unconfirmed',1),(2,'qa2','QA 크림','QA','lotion/cream','unconfirmed',1)"))
        db.commit()
    for pid in (1, 2):
        guest_client.post('/api/vanity', json={'product_id': pid, 'routine_types': ['day']})
    response = guest_client.post('/analysis/routine', data={'routine_type': 'day'}, follow_redirects=False)
    url = response.headers['location']
    assert 'https://example.com/original' in guest_client.get(url).text
    with db_session() as db:
        saved = json.loads(db.execute(text('SELECT result_json FROM analysis_run')).scalar_one())
        assert saved['routine_report']['products'][0]['source']['accessed_at'] == '2026-12-01'
        db.execute(text("UPDATE evidence_source SET source_url='https://example.com/current'"))
        db.commit()
    assert 'https://example.com/original' in guest_client.get(url).text
    # 예전 기록에는 현재 링크라고 표시하고 저장 결과는 바꾸지 않아요.
    for product in saved['routine_report']['products']:
        product.pop('source')
    legacy = json.dumps(saved, ensure_ascii=False)
    with db_session() as db:
        db.execute(text('UPDATE analysis_run SET result_json=:body'), {'body': legacy})
        db.commit()
    html = guest_client.get(url).text
    assert '현재 제품 정보 원문 보기' in html and 'https://example.com/current' in html
    with db_session() as db:
        assert db.execute(text('SELECT result_json FROM analysis_run')).scalar_one() == legacy
