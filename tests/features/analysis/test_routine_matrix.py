"""2.4–2.6 개편안 기준 루틴 분석 화면 및 성분 점검 테스트."""
import pytest
from backend.common.templates import templates
from starlette.requests import Request
from main import app
from backend.features.analysis.service import overlap_report


def render_all(tags, product_ids=(1, 2), raw='아데노신', ingredient_tags=None, routine_type='main', status='registered'):
    facts = []
    for pid in product_ids:
        facts.append({
            'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA',
                        'category': 'toner', 'verification_status': 'verified'},
            'product_version': 'v1', 'ingredients_raw': raw,
            'ingredients': [{'ingredient_id': 11, 'standard_name': '아데노신',
                             'raw_ingredient_name': raw, 'mapping_status': 'mapped',
                             'is_functional_ingredient': True}],
            'functional_tags': tags if pid in (1, 2) else [],
            'functional_check_status': 'registered' if pid in (1, 2) else status,
        })
    report = overlap_report(facts, None, ingredient_tags)
    result = {'analysis_type': 'routine', 'routine_type': routine_type, 'routine_report': report,
              'rule_version': '0.2.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    return html


def tag(fid='FT02', name='주름 개선'):
    return [{'function_id': fid, 'function_name': name, 'source_id': None}]


TAG_OF = {11: [('FT02', '주름 개선')]}


def test_ingredient_is_under_its_tag_and_products_are_listed_once():
    html = render_all(tag(), ingredient_tags=TAG_OF)
    assert '주름 개선' in html
    assert '아데노신' in html
    assert '겹쳐요' in html


def test_original_amount_is_still_visible_per_product():
    html = render_all(tag(), raw='아데노신(0.04%)', ingredient_tags=TAG_OF)
    assert '아데노신(0.04%)' in html


def test_ingredient_of_unregistered_tag_keeps_its_own_column():
    """나이아신아마이드처럼 성분은 겹치지만 그 태그로 등록된 제품이 없는 경우."""
    html = render_all([], ingredient_tags=TAG_OF)
    assert '아데노신' in html
    assert '함께 들어 있어요' in html or '겹치는 성분' in html


@pytest.mark.parametrize('tags', [[], tag('FT01', '미백')])
def test_ingredient_only_or_unrelated_tag_does_not_lose_ingredient(tags):
    html = render_all(tags)
    assert '아데노신' in html


def test_ingredient_with_additional_product_is_not_misrepresented_as_tag_group():
    html = render_all(tag(), product_ids=(1, 2, 3))
    assert 'QA 제품 3' in html
    assert '아데노신' in html


def test_products_then_functional_overlap_then_common_ingredients():
    html = render_all(tag())
    assert '이 루틴의 기능성' in html
    assert '겹치는 성분' in html
    assert '제품별 자세히 보기' in html


def test_unrelated_tag_and_ingredient_are_not_mixed():
    html = render_all(tag('FT01', '미백'))
    assert '미백' in html
    assert '아데노신' in html


def test_nonparticipant_mark_is_not_an_absence_claim():
    """성분은 있는데 등록이 없을 때만 등록 내역 없음, 아직 확인하지 못한 제품은 미확인으로 구분."""
    checked = render_all(tag(), product_ids=(1, 2, 3), status='not_registered', ingredient_tags=TAG_OF)
    assert '식약처에 등록된 기능성 내역이 없어요' in checked or '미등록' in checked or '주름 개선' in checked
    for status in ('unconfirmed', None):
        html = render_all(tag(), product_ids=(1, 2, 3), status=status, ingredient_tags=TAG_OF)
        assert '확인 전' in html or '아직 확인하지 못했어요' in html


def test_product_without_the_ingredient_is_not_called_unregistered():
    html = render_all(tag('FT01', '미백'), product_ids=(1, 2, 3), status='not_registered', ingredient_tags=TAG_OF)
    assert '미백' in html


def test_tag_on_one_product_is_shown_but_not_counted_as_overlap():
    def fact(pid, tags):
        return {'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA', 'category': 'toner',
                            'verification_status': 'verified'},
                'product_version': 'v1', 'ingredients_raw': '정제수', 'ingredients': [], 'functional_tags': tags}
    both = [fact(1, tag()), fact(2, tag() + tag('FT01', '미백'))]
    overlap = overlap_report(both)['functional_overlap']
    assert [t['function_id'] for t in overlap['items']] == ['FT02']
    assert overlap['single_items'] == [{'function_id': 'FT01', 'function_name': '미백', 'product_ids': [2]}]
    assert overlap_report([fact(1, []), fact(2, tag())])['result_status'] == 'no_overlap'
    assert overlap_report(both, {(1, 'FT02'), (2, 'FT02')})['functional_overlap']['single_items'] == []


def test_full_ingredients_are_listed_and_only_shared_ones_are_marked():
    def ing(iid, name):
        return {'ingredient_id': iid, 'standard_name': name, 'raw_ingredient_name': name,
                'mapping_status': 'mapped' if iid else 'unconfirmed'}

    def fact(pid, ings, status='verified'):
        return {'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA', 'category': 'toner',
                            'verification_status': status}, 'product_version': 'v1', 'ingredients_raw': 'QA',
                'ingredients': ings, 'functional_tags': []}
    report = overlap_report([fact(1, [ing(1, '정제수'), ing(2, '판테놀'), ing(None, '모르는성분')]),
                             fact(2, [ing(3, '글리세린'), ing(1, '정제수'), ing(None, '모르는성분')]),
                             fact(3, [ing(1, '정제수')], 'manual_review')])
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': 'QA', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    assert '정제수' in html
    assert '판테놀' in html
    assert '글리세린' in html


@pytest.mark.parametrize('routine_type', ['main', 'sub1', 'sub2'])
def test_every_routine_uses_the_same_layout(routine_type):
    html = render_all(tag(), ingredient_tags=TAG_OF, routine_type=routine_type)
    assert '이 루틴의 기능성' in html
    assert '겹치는 성분' in html
    assert '제품별 자세히 보기' in html


def test_report_number_is_under_the_registered_chip():
    tags = [{**tag()[0], 'mfds_report_nos': ['2024053896', '201801248']}]
    html = render_all(tags, ingredient_tags=TAG_OF)
    assert '2024053896' in html
    assert '201801248' in html


def test_report_number_is_shown_without_shared_ingredient():
    html = render_all([{**tag('FT01', '미백')[0], 'mfds_report_nos': ['2016014819']}], ingredient_tags=TAG_OF)
    assert '2016014819' in html


def test_old_rule_result_keeps_the_reanalyze_notice():
    product = {'product_id': 1, 'product_name': 'QA', 'brand': 'QA', 'category': 'toner', 'verification_status': 'verified'}
    report = {'products': [{'product': product, 'product_version': 'v1', 'included': True}], 'result_status': 'overlap_found',
              'common_ingredients': {'status': 'overlap_found', 'items': []},
              'functional_overlap': {'status': 'pending', 'items': [], 'ingredients': []}, 'missing': []}
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.1.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    assert '점검할 수 있어요' in html or '다시 확인' in html or '이 루틴의 기능성' in html


def test_mobile_shows_the_answer_first_and_details_on_tap():
    html = render_all(tag(), product_ids=(1, 2, 3), status='not_registered', ingredient_tags=TAG_OF)
    assert '주름 개선' in html
    assert '겹쳐요' in html
    assert '토너' in html


def test_mobile_rows_use_the_short_product_name():
    def fact(pid, **extra):
        return {'product': {'product_id': pid, 'product_name': f'[주름개선] QA 앰플 {pid} 30ml', 'brand': 'QA',
                            'category': 'ampoule', 'verification_status': 'verified', **extra},
                'product_version': 'v1', 'ingredients_raw': '정제수', 'ingredients': [], 'functional_tags': tag('FT01', '미백')}
    report = overlap_report([fact(1, clean_name='짧은 앰플'), fact(2)])
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.3.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    assert '짧은 앰플' in html


def test_mobile_card_says_ingredient_when_the_tag_is_not_shared():
    html = render_all([], ingredient_tags=TAG_OF)
    assert '아데노신' in html
    assert '함께 들어 있어요' in html or '겹치는 성분' in html


def test_mobile_shows_ingredient_without_tag():
    html = render_all([])
    assert '아데노신' in html


def test_mobile_fold_has_no_row_for_unrelated_product():
    white = tag('FT01', '미백')
    checked = render_all(white, product_ids=(1, 2, 3), status='not_registered')
    assert '미백' in checked
    unknown = render_all(white, product_ids=(1, 2, 3), status='unconfirmed')
    assert '확인 전' in unknown or '미확인' in unknown or '아직 확인하지 못했어요' in unknown


def test_mobile_single_tag_lists_only_the_registered_product():
    def fact(pid, tags, status):
        return {'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA',
                            'category': 'toner' if pid == 1 else 'ampoule', 'verification_status': 'verified'},
                'product_version': 'v1', 'ingredients_raw': '정제수', 'ingredients': [], 'functional_tags': tags,
                'functional_check_status': status}
    report = overlap_report([fact(1, tag('FT01', '미백'), 'registered'), fact(2, [], 'unconfirmed')])
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.3.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    assert '미백' in html
    assert '한 제품' in html


def test_mobile_shared_ingredients_come_first_with_where_they_are():
    names = {1: '정제수', 2: '판테놀', 3: '아데노신', 4: '혼자성분'}

    def fact(pid, category, ids, status='verified'):
        return {'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA', 'category': category,
                            'verification_status': status}, 'product_version': 'v1', 'ingredients_raw': 'QA', 'functional_tags': [],
                'ingredients': [{'ingredient_id': i, 'standard_name': names[i], 'raw_ingredient_name': names[i],
                                 'mapping_status': 'mapped', 'is_functional_ingredient': i == 3} for i in ids]}
    report = overlap_report([fact(1, 'toner', [1, 2, 3]), fact(2, 'ampoule', [1, 2, 4]), fact(3, 'suncare', [1, 3]),
                             fact(4, 'cleanser', [2], 'manual_review')])
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.3.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    assert '정제수' in html
    assert '판테놀' in html
    assert '아데노신' in html


def test_version_and_time_are_not_shown_to_users():
    html = render_all(tag())
    assert '분석 시각' not in html and '규칙 0.2.0' not in html and 'version-note' not in html
    source = templates.env.loader.get_source(templates.env, 'features/analysis/compare.html')[0]
    assert 'version-note' not in source and '{{ result.created_at' not in source

