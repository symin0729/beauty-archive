"""비교 표 다운로드는 저장된 전체 제품을 유지하고 본인만 받을 수 있다."""
from fastapi.testclient import TestClient
from sqlalchemy import text
from main import app
from tests.features.analysis.test_replace import seed


def test_download_includes_three_products_and_preserves_snapshot(guest_client, db_session):
    seed(db_session)
    with db_session() as db:
        db.execute(text("UPDATE product SET product_name=:name WHERE product_id=5"), {"name": '<script>제품</script>'})
        db.commit()
    created = guest_client.post('/api/compare', json={'base_product_id': 1, 'product_ids': [4, 5]})
    assert created.status_code == 201
    cid = created.json()['comparison_id']
    page = guest_client.get(f'/compare/{cid}')
    assert '<details class="cc-full-table">' in page.text
    assert f'href="/compare/{cid}/download"' in page.text
    with db_session() as db:
        db.execute(text("UPDATE product SET product_name='변경된 이름' WHERE product_id=1"))
        db.commit()
    download = guest_client.get(f'/compare/{cid}/download')
    assert download.status_code == 200
    assert download.headers['content-type'].startswith('text/html')
    assert download.headers['content-disposition'] == f'attachment; filename="beauty-archive-comparison-{cid}.html"'
    assert download.headers['cache-control'] == 'private, no-store'
    assert '테스트 토너' in download.text and '변경된 이름' not in download.text
    assert '제품 A' in download.text and '제품 B' in download.text and '제품 C' in download.text
    assert '&lt;script&gt;제품&lt;/script&gt;' in download.text
    assert '<script>제품</script>' not in download.text
    assert '<details class="facts-ingredients-fold" open>' in download.text
    assert '원료적 효능·연구 근거' in download.text
    labels = ['식약처 기능성', '원료적 효능·연구 근거', '알레르기 유발 성분', '향료', '오일/유지', '에센셜 오일', '실리콘', '가용화제', '전성분', '제품 정보 출처']
    positions = [download.text.index(f'>{label}</th>') for label in labels]
    assert positions == sorted(positions)
    assert download.text.count('성분에 관한 연구예요. 이 제품으로 진행한 연구나 제품 효과를 뜻하지 않아요.') == 1
    assert download.text.index('class="facts-research-note"') > download.text.index('</table>')
    assert 'class="facts-col-group"' in download.text and 'class="facts-col-label"' in download.text


    assert '<link rel="stylesheet"' not in download.text


def test_download_is_private_and_missing_results_match(guest_client, db_session):
    seed(db_session)
    result = guest_client.post('/api/compare', json={'base_product_id': 1, 'product_ids': [4]}).json()
    cid = result['comparison_id']
    other = TestClient(app)
    other.post('/start', data={'agree_terms': 'on', 'age_confirmed': 'on'})
    forbidden = other.get(f'/compare/{cid}/download')
    missing = other.get('/compare/999999/download')
    assert forbidden.status_code == missing.status_code == 404
    assert '테스트 토너' not in forbidden.text


def test_three_product_summary_keeps_ingredients_in_full_table(guest_client, db_session):
    seed(db_session)
    result = guest_client.post('/api/compare', json={'base_product_id': 1, 'product_ids': [4, 5]}).json()
    html = guest_client.get('/compare/' + str(result['comparison_id'])).text
    assert '세 제품, 어떤 점이 다를까요?' in html
    assert '</span> 차이점</h2>' in html and '</span> 원료적 효능 성분</h2>' in html
    assert '식약처 기능성 인정 여부' in html
    assert '전성분을 자세히 비교해요' not in html
    assert 'data-cc-pair' not in html
    table = html.split('<details class="cc-full-table">', 1)[1]
    assert '나이아신아마이드' in table
    assert '제품 A' in table and '제품 B' in table and '제품 C' in table
    assert f'/compare/{result["comparison_id"]}/download' in table


def test_missing_ingredients_are_not_reported_as_equal(guest_client, db_session):
    seed(db_session)
    with db_session() as db:
        db.execute(text('DELETE FROM product_ingredient WHERE product_id IN (1, 4)'))
        db.execute(text('UPDATE product SET ingredients_raw=NULL WHERE product_id IN (1, 4)'))
        db.commit()
    result = guest_client.post('/api/compare', json={'base_product_id': 1, 'product_ids': [4]}).json()
    html = guest_client.get('/compare/' + str(result['comparison_id'])).text
    assert '전성분 정보가 없어요' in html
    same_section = html.split('id="cc-general"', 1)[1].split('id="cc-unknown"', 1)[0]
    assert '향료 표기 · 표기가 같아요' not in same_section
    assert '알레르기 유발 성분 · 표기가 같아요' not in same_section


def test_functional_status_distinguishes_product_and_ingredient():
    from backend.common.templates import templates
    template = templates.env.get_template('features/analysis/_functional_status.html')
    base = {'functional_check_status': 'not_registered', 'functional_tags': [], 'functional_checked_at': '2026-12-18',
            'ingredients': [{'ingredient_id': 1, 'mapping_status': 'mapped', 'is_functional_ingredient': False, 'raw_ingredient_name': '정제수'}]}
    def render(**changes):
        return template.render(cols=[{**base, **changes}])
    confirmed = render(functional_check_status='registered', functional_tags=[{'function_name': '주름 개선'}])
    assert 'aria-label="있음">O</strong><span>주름 개선</span>' in confirmed
    ingredient = render(ingredients=[{'ingredient_id': 2, 'mapping_status': 'mapped', 'is_functional_ingredient': True, 'raw_ingredient_name': '아데노신'}])
    assert 'aria-label="없음">X</strong>' in ingredient
    assert 'aria-label="있음">O</strong><span>아데노신</span>' in ingredient
    neither = render()
    assert neither.count('aria-label="없음">X</strong>') == 2
    pending = render(functional_check_status='unconfirmed')
    assert '<span class="cc-ox-pending">확인 중</span>' in pending
    assert pending.count('aria-label="없음">X</strong>') == 1
    incomplete = render(ingredients=[])
    assert '<span class="cc-ox-pending">확인 중</span>' in incomplete
    unmatched = render(ingredients=[{'ingredient_id': None, 'mapping_status': 'unconfirmed', 'is_functional_ingredient': False, 'raw_ingredient_name': '미확인 성분'}])
    assert '<span class="cc-ox-pending">확인 중</span>' in unmatched
    confirmed_with_ingredient = render(functional_check_status='registered', functional_tags=[{'function_name': '주름 개선'}], ingredients=[{'ingredient_id': 2, 'mapping_status': 'mapped', 'is_functional_ingredient': True, 'raw_ingredient_name': '아데노신'}])
    assert confirmed_with_ingredient.count('aria-label="있음">O</strong>') == 2


def test_comparison_has_four_numbered_sections(guest_client, db_session):
    seed(db_session)
    result = guest_client.post('/api/compare', json={'base_product_id': 1, 'product_ids': [4]}).json()
    html = guest_client.get('/compare/' + str(result['comparison_id'])).text
    for step in range(1, 5):
        assert f'<span class="cc-step-number">{step}</span>' in html
    assert html.count('class="cc-step-number"') == 4
    assert '<details class="cc-unknown-detail">' not in html or html.index('cc-unknown-detail') < html.index('id="cc-general"')


def test_comparison_facts_show_presence_and_names():
    from backend.common.templates import templates
    source = templates.env.loader.get_source(templates.env, 'features/analysis/compare.html')[0]
    macros = source[source.index('{% macro presence'):source.index('{% macro unknown')]
    fact = templates.env.from_string(macros).module.fact
    base = {'ingredients': [{'ingredient_id': 1}], 'allergens': [], 'fragrance_status': 'not_listed', 'fragrance_names': [], 'oil_ingredients': {'oil': [], 'essential_oil': [], 'silicone': [], 'solubilizer': []}}
    assert 'aria-label="표기 없음">X</strong>' in fact('fragrance', base)
    assert 'aria-label="표기 있음">O</strong>' in fact('fragrance', {**base, 'fragrance_status': 'listed', 'fragrance_names': ['향료']})
    assert '향료' in fact('fragrance', {**base, 'fragrance_status': 'listed', 'fragrance_names': ['향료']})
    allergen = fact('allergen', {**base, 'allergens': [{'allergen_name': '리날룰'}]})
    assert '표기 있음' in allergen and '리날룰' in allergen
    oil = fact('silicone', {**base, 'oil_ingredients': {**base['oil_ingredients'], 'silicone': ['다이메티콘']}})
    assert '다이메티콘' in oil and 'aria-label="표기 있음">O</strong>' in oil
    for key in ('oil', 'essential_oil', 'solubilizer'):
        assert 'aria-label="표기 없음">X</strong>' in fact(key, base)
    assert '확인 중' in fact('silicone', {**base, 'oil_ingredients': None})
    assert '확인 중' in fact('allergen', {**base, 'ingredients': []})
    assert '확인 중' in fact('fragrance', {**base, 'fragrance_status': 'unknown'})


def test_oil_types_have_separate_rows_and_allergen_note_follows_differences(guest_client, db_session):
    seed(db_session)
    result = guest_client.post('/api/compare', json={'base_product_id': 1, 'product_ids': [4]}).json()
    html = guest_client.get('/compare/' + str(result['comparison_id'])).text
    common = html.split('id="cc-general"', 1)[1].split('cc-full-table', 1)[0]
    assert '<th scope="row">실리콘</th>' not in common
    assert html.index('id="cc-diff"') < html.index('id="cc-allergen-definition"') < html.index('id="cc-general"')


def test_oil_names_are_not_combined_across_types():
    from backend.common.templates import templates
    source = templates.env.loader.get_source(templates.env, 'features/analysis/compare.html')[0]
    fact = templates.env.from_string(source[source.index('{% macro presence'):source.index('{% macro unknown')]).module.fact
    oils = {'oil': ['스쿠알란'], 'essential_oil': ['라벤더오일'], 'solubilizer': ['폴리솔베이트20'], 'silicone': ['다이메티콘']}
    col = {'ingredients': [{'ingredient_id': 1}], 'oil_ingredients': oils}
    for key, names in oils.items():
        rendered = fact(key, col)
        assert names[0] in rendered
        assert rendered.count('aria-label="표기 있음">O</strong>') == 1
        for other, other_names in oils.items():
            if other != key:
                assert other_names[0] not in rendered


def test_common_ingredients_require_all_products_and_confirmed_ids():
    from backend.common.templates import templates
    template = templates.env.get_template('features/analysis/_common_ingredients.html')
    def ing(i, name, status='mapped'):
        return {'ingredient_id': i, 'standard_name': name, 'raw_ingredient_name': name, 'mapping_status': status}
    cols = [{'ingredients': [ing(1, '정제수'), ing(2, '글리세린'), ing(1, '정제수')]},
            {'ingredients': [ing(1, '정제수'), ing(2, '글리세린')]},
            {'ingredients': [ing(1, '정제수'), ing(3, '아데노신'), ing(None, '미확인', 'unconfirmed')]}]
    html = template.render(cols=cols)
    assert '<strong>1개</strong>' in html
    assert '<li>정제수</li>' in html
    assert '<li>글리세린</li>' not in html
    assert '<li>미확인</li>' not in html
    assert '제외했어요' in html
    pair = template.render(cols=cols[:2])
    assert '<strong>2개</strong>' in pair
    assert '<li>글리세린</li>' in pair
    missing = template.render(cols=[cols[0], {'ingredients': []}])
    assert '공통 성분을 확인할 수 없어요' in missing
    assert '<strong>0개</strong>' not in missing


def test_general_ingredients_summary_and_folded_research():
    from backend.common.templates import templates
    col = {'general_tags': [{'function_name': '보습', 'ingredient_names': ['판테놀'],
        'evidences': [{'raw_ingredient_name': '판테놀', 'evidence_summary': '연구 요약 원문'}]}]}
    summary = templates.env.get_template('features/analysis/_general_ingredients.html').render(cols=[col, {'general_tags': []}])
    assert '판테놀' in summary and 'aria-label="검토된 원료적 효능 성분 없음">X</strong>' in summary
    for name in ['보습', '피부장벽', '진정', '피지', '각질']:
        assert f'<th scope="row">{name}</th>' in summary
    assert 'data-show-research' in summary
    assert '원료적 효능 근거는 전체 비교표에서 자세히 볼 수 있어요.' in summary
    assert summary.index('검토가 완료된 연구') < summary.index('원료적 효능 근거는') < summary.index('성분에 관한 연구로')
    assert '연구 요약 원문' not in summary
    full = templates.env.loader.get_source(templates.env, 'common/components/comparison_table.html')[0]
    research = full[full.index('{% if show_general_details'):full.index('<tr><th class="row-label" scope="row" colspan="2">알레르기')]
    html = templates.env.from_string(research).render(columns=[col], show_general_details=True)
    assert '<details class="facts-research-fold">' in html
    assert '<summary>근거 자세히 보기</summary>' in html
    assert html.count('판테놀') == 1
    assert html.index('<strong>판테놀</strong>') < html.index('<details class="facts-research-fold">')
    folded = html.split('<details class="facts-research-fold">', 1)[1].split('</details>', 1)[0]
    assert '판테놀' not in folded and '연구 요약 원문' in folded
    assert '연구 요약 원문' in html
    assert 'rowspan="5">원료적 효능·연구 근거' in html
    assert '관련 연구가 있는 성분' not in html
    for name in ['보습', '피부장벽', '진정', '피지', '각질']:
        assert f'scope="row">{name}</th>' in html
    assert '성분에 관한 연구예요.' not in html
    assert '이 제품으로 한 연구가 아니에요.' not in html
    exported = templates.env.from_string(research).render(columns=[col], show_general_details=True, export_table=True)
    assert '<details class="facts-research-fold" open>' in exported
    assert '연구 요약 원문' in exported


def test_full_table_presence_keeps_unknown_separate():
    from backend.common.templates import templates
    source = templates.env.loader.get_source(templates.env, 'common/components/comparison_table.html')[0]
    macro = source[source.index('{% macro marked_names'):source.index('{% set shared_ids')]
    render = templates.env.from_string(macro).module.marked_names
    assert '표기 있음' in render(['스쿠알란'], True) and '스쿠알란' in render(['스쿠알란'], True)
    assert '표기 없음' in render([], True)
    assert '확인 중' in render([], False) and '>X<' not in render([], False)


def test_ingredient_labels_emphasize_functional_without_losing_order():
    from backend.common.templates import templates
    source = templates.env.loader.get_source(templates.env, 'common/components/comparison_table.html')[0]
    macro = source[source.index('{% macro ingredient_row'):source.index('{% set shared_ids')]
    render = templates.env.from_string(macro).module.ingredient_row
    html = render({'raw_ingredient_name': '아데노신', 'ingredient_id': 7,
        'is_functional_ingredient': True, 'mapping_status': 'mapped'}, [7])
    assert 'facts-ingredient-functional' in html
    assert 'facts-ingredient-shared' in html
    assert 'facts-ingredient-badges' not in html
    assert html.count('아데노신') == 1
    regular = render({'raw_ingredient_name': '정제수', 'ingredient_id': 1,
        'is_functional_ingredient': False, 'mapping_status': 'mapped'}, [])
    assert 'facts-ingredient-functional' not in regular
    assert 'facts-ingredient-badges' not in regular
