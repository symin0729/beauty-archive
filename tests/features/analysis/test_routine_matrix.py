"""기능성 태그(등록)와 공통 기능성 성분(들어 있음)을 나눠 보여 주고, 저장된 사실을 빠뜨리지 않는다."""
import pytest
from backend.common.templates import templates
from starlette.requests import Request
from main import app
from backend.features.analysis.service import overlap_report


def folds(html):
    """휴대폰 첫 화면(요약 카드)만."""
    return html.split('class="routine-brief"', 1)[1].split('</section>', 1)[0]


def render(*args, **kwargs):
    """휴대폰 첫 화면을 뺀 화면 (넓은 화면 표 검사용)."""
    html = render_all(*args, **kwargs)
    if 'class="routine-brief"' not in html:
        return html
    return html.replace(folds(html), '', 1)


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
    html = render(tag(), ingredient_tags=TAG_OF)
    part = html.split('class="routine-matrix-tags routine-wide-only"', 1)[1].split('</tbody>', 1)[0]
    assert part.count('✓ 등록') == 2
    assert part.count('routine-matrix-tag-ingredient">아데노신</p>') == 2
    assert html.count('class="product-card"') == 2
    assert 'class="routine-matrix-ingredient-only"' not in html


def test_original_amount_is_still_visible_per_product():
    html = render(tag(), raw='아데노신(0.04%)', ingredient_tags=TAG_OF)
    assert html.count('routine-matrix-tag-ingredient">아데노신<wbr>(0.04%)') == 2


def test_ingredient_of_unregistered_tag_keeps_its_own_column():
    """나이아신아마이드처럼 성분은 겹치지만 그 태그로 등록된 제품이 없는 경우."""
    html = render([], ingredient_tags=TAG_OF)
    part = html.split('class="routine-matrix-tags routine-wide-only"', 1)[1].split('</tbody>', 1)[0]
    assert '[주름 개선]' in part and '등록 제품 없음' in part
    assert '✓ 등록' not in part and part.count('아데노신</p>') == 2


@pytest.mark.parametrize('tags', [[], tag('FT01', '미백')])
def test_ingredient_only_or_unrelated_tag_does_not_lose_ingredient(tags):
    html = render(tags)
    assert 'class="routine-matrix-ingredient-only"' in html
    assert 'routine-matrix-ingredient">아데노신</p>' in html


def test_ingredient_with_additional_product_is_not_misrepresented_as_tag_group():
    html = render(tag(), product_ids=(1, 2, 3))
    assert 'class="routine-matrix-ingredient-only"' in html
    assert 'QA 제품 3' in html


def test_products_then_functional_overlap_then_common_ingredients():
    html = render(tag())
    assert html.index('① 분석한 제품') < html.index('② 기능성 태그와 성분') < html.index('③ 전성분')
    header = html.split('<thead>', 1)[1].split('</thead>', 1)[0]
    body = html.split('</thead>', 1)[1].split('</table>', 1)[0]
    assert header.count('class="product-card"') == 2
    assert 'class="product-card"' not in body
    assert body.count('<details class="routine-ingredients-fold">') == 2
    assert html.count('<details class="routine-wide-open">') == 2  # ①·③은 휴대폰에서만 접힌다
    assert html.count('routine-matrix-ingredient">아데노신</p>') == 2


def test_unrelated_tag_and_ingredient_are_not_mixed():
    # 미백 태그는 공통이지만 공통 성분은 아데노신뿐인 경우에도 서로 다른 칸에 나온다.
    html = render(tag('FT01', '미백'))
    tag_part, ing_part = html.split('② 기능성 태그', 1)[1].split('class="routine-matrix-ingredient-only"', 1)
    assert '[미백]' in tag_part and '아데노신' not in tag_part
    assert '아데노신' in ing_part and '[미백]' not in ing_part
    assert '성분 없음' not in html


def test_nonparticipant_mark_is_not_an_absence_claim():
    """성분은 있는데 등록이 없을 때만 "등록 없음", 아직 확인하지 못한 제품은 "확인 전"으로 나눈다."""
    checked = render(tag(), product_ids=(1, 2, 3), status='not_registered', ingredient_tags=TAG_OF)
    assert checked.count('— 등록 없음') == 2 and '식약처에 등록된 내역이 없어요' in checked  # 설명 1 + 칸 1
    assert '확인 전</span>' not in checked
    for status in ('unconfirmed', None):
        html = render(tag(), product_ids=(1, 2, 3), status=status, ingredient_tags=TAG_OF)
        assert html.count('? 확인 전') == 2 and '등록 여부를 아직 확인하지 못했어요' in html
        assert '— 등록 없음' not in html


def test_product_without_the_ingredient_is_not_called_unregistered():
    """그 태그의 성분도 등록도 없으면 원래 해당하지 않는 제품: "등록 없음" 칩과 설명을 내지 않는다."""
    html = render(tag('FT01', '미백'), product_ids=(1, 2, 3), status='not_registered', ingredient_tags=TAG_OF)
    white = html.split('[미백]', 1)[1].split('</tr>', 1)[0]
    assert white.count('✓ 등록') == 2 and '등록 없음' not in white and '해당 없음' in white
    only_tag = render(tag('FT01', '미백'), product_ids=(1, 2, 3), status='not_registered')
    assert '등록 없음' not in only_tag and '식약처에 등록된 내역이 없어요' not in only_tag


def test_tag_on_one_product_is_shown_but_not_counted_as_overlap():
    """구달 앰플(주름 개선) + 온리 포맨 로션(미백·주름 개선): 미백도 보이되 겹침은 아니다."""
    def fact(pid, tags):
        return {'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA', 'category': 'toner',
                            'verification_status': 'verified'},
                'product_version': 'v1', 'ingredients_raw': '정제수', 'ingredients': [], 'functional_tags': tags}
    both = [fact(1, tag()), fact(2, tag() + tag('FT01', '미백'))]
    overlap = overlap_report(both)['functional_overlap']
    assert [t['function_id'] for t in overlap['items']] == ['FT02']
    assert overlap['single_items'] == [{'function_id': 'FT01', 'function_name': '미백', 'product_ids': [2]}]
    # 한 제품에만 있는 태그로는 중복 판정이 되지 않는다.
    assert overlap_report([fact(1, []), fact(2, tag())])['result_status'] == 'no_overlap'
    # 검토가 끝나지 않은 태그는 넣지 않는다.
    assert overlap_report(both, {(1, 'FT02'), (2, 'FT02')})['functional_overlap']['single_items'] == []


def test_full_ingredients_are_listed_and_only_shared_ones_are_marked():
    """③: 제품마다 전성분 전체를 원문 순서로, 공통 성분만 표시. 제외 제품의 성분은 공통으로 표시하지 않는다."""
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
    grid = html.split('class="routine-ingredients-grid"', 1)[1].split('</table>', 1)[0]
    first = grid.split('</section>', 1)[0]
    assert first.index('정제수') < first.index('판테놀') < first.index('모르는성분')
    assert '글리세린' in grid
    assert grid.count('(공통 성분)') == 2 and grid.count('ing-shared') == 2
    assert '전성분 3개 · 공통 1개' in first


@pytest.mark.parametrize('routine_type', ['main', 'sub1', 'sub2'])
def test_every_routine_uses_the_same_layout(routine_type):
    html = render(tag(), ingredient_tags=TAG_OF, routine_type=routine_type)
    assert html.index('① 분석한 제품') < html.index('② 기능성 태그와 성분') < html.index('③ 전성분')
    assert 'functional-overlap-groups' not in html


def test_report_number_is_under_the_registered_chip():
    """번호는 제품의 등록 번호라 칩 아래, 성분보다 위. 10자리는 보고번호, 9자리는 심사번호."""
    tags = [{**tag()[0], 'mfds_report_nos': ['2024053896', '201801248']}]
    html = render(tags, ingredient_tags=TAG_OF)
    line = '<p class="routine-matrix-report-no">보고번호 2024053896, 심사번호 201801248</p>'
    assert html.count(line) == 2
    cell = html.split('class="routine-matrix-function"', 1)[1].split('<td>', 1)[1].split('</td>', 1)[0]
    assert cell.index('✓ 등록') < cell.index(line) < cell.index('아데노신</p>')
    assert 'routine-matrix-report-no' not in render(tag(), ingredient_tags=TAG_OF)


def test_report_number_is_shown_without_shared_ingredient():
    html = render([{**tag('FT01', '미백')[0], 'mfds_report_nos': ['2016014819']}], ingredient_tags=TAG_OF)
    assert html.count('<p class="routine-matrix-report-no">보고번호 2016014819</p>') == 2


def test_old_rule_result_keeps_the_reanalyze_notice():
    """12-13 전 기준(0.1.0)으로 저장된 기록: 중복이 없다고 말하지 않고 다시 분석하라고 안내한다."""
    product = {'product_id': 1, 'product_name': 'QA', 'brand': 'QA', 'category': 'toner', 'verification_status': 'verified'}
    report = {'products': [{'product': product, 'product_version': 'v1', 'included': True}], 'result_status': 'overlap_found',
              'common_ingredients': {'status': 'overlap_found', 'items': []},
              'functional_overlap': {'status': 'pending', 'items': [], 'ingredients': []}, 'missing': []}
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.1.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    html = templates.env.get_template('features/analysis/result.html').render(result=result, request=request)
    assert '다시 분석하면 새 기준으로 보여 드려요' in html


def test_mobile_shows_the_answer_first_and_details_on_tap():
    """휴대폰: 겹치는 기능성·제품·성분이 먼저 보이고, 등록 여부와 번호는 눌러야 나온다."""
    html = render_all(tag(), product_ids=(1, 2, 3), status='not_registered', ingredient_tags=TAG_OF)
    assert '주름 개선 기능성이 겹쳐요.' in html
    part = folds(html)
    assert part.index('무엇이 겹치나요?') < part.index('더 알아보기') and '<details open' not in part
    front, body = part.split('<details class="brief-more">', 1)
    assert '제품 <strong>2개</strong>가 주름 개선 기능성으로 등록돼 있어요.' in front
    assert front.count('<img') == 2 and '아데노신' in front
    assert body.count('class="tag-fold-name"><small>QA</small>QA 제품') == 3  # 펼친 줄마다 제품 이름
    assert '✓ 등록' not in front and '보고번호' not in front
    assert body.count('✓ 등록</span>') == 2 and body.count('— 등록 없음</span>') == 1
    assert '— 등록 없음: 식약처에 등록된 내역이 없어요' in body and '확인 전' not in body


def test_mobile_rows_use_the_short_product_name():
    """제품별 등록 정보: 판촉 문구를 뺀 clean_name을 쓰고, 없으면(예전 기록) 원래 이름."""
    def fact(pid, **extra):
        return {'product': {'product_id': pid, 'product_name': f'[주름개선] QA 앰플 {pid} 30ml', 'brand': 'QA',
                            'category': 'ampoule', 'verification_status': 'verified', **extra},
                'product_version': 'v1', 'ingredients_raw': '정제수', 'ingredients': [], 'functional_tags': tag('FT01', '미백')}
    report = overlap_report([fact(1, clean_name='짧은 앰플'), fact(2)])
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.3.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    rows = folds(templates.env.get_template('features/analysis/result.html').render(result=result, request=request)).split('class="tag-fold-rows"', 1)[1]
    assert '<small>QA</small>짧은 앰플</span>' in rows and '[주름개선] QA 앰플 1' not in rows
    assert '<small>QA</small>[주름개선] QA 앰플 2 30ml</span>' in rows


def test_mobile_card_says_ingredient_when_the_tag_is_not_shared():
    """등록 제품이 2개 미만이면 "등록돼 있어요"가 아니라 성분이 함께 들었다고 말한다."""
    html = render_all([], ingredient_tags=TAG_OF)
    part = folds(html)
    assert '주름 개선 성분이 제품 <strong>2개</strong>에 함께 들어 있어요.' in part
    assert '기능성으로 등록돼' not in part and '주름 개선 기능성이 겹쳐요' not in html


def test_mobile_shows_ingredient_without_tag():
    part = folds(render_all([]))
    assert '이 기능성 성분이 제품 <strong>2개</strong>에 함께 들어 있어요.' in part


def test_mobile_fold_has_no_row_for_unrelated_product():
    """성분도 등록도 없는 제품은 줄을 만들지 않고, 확인 전인 제품은 남긴다."""
    white = tag('FT01', '미백')
    checked = folds(render_all(white, product_ids=(1, 2, 3), status='not_registered'))
    assert checked.count('<li>\n    <strong>') == 2 and '등록 없음' not in checked
    unknown = folds(render_all(white, product_ids=(1, 2, 3), status='unconfirmed'))
    assert unknown.count('<li>\n    <strong>') == 3 and unknown.count('? 확인 전</span>') == 1
    assert '? 확인 전: 등록 여부를 아직 확인하지 못했어요' in unknown


def test_mobile_single_tag_lists_only_the_registered_product():
    """제품 1개에만 있는 기능성: 등록된 제품만 줄로, 확인 전인 제품은 한 줄로 묶는다."""
    def fact(pid, tags, status):
        return {'product': {'product_id': pid, 'product_name': f'QA 제품 {pid}', 'brand': 'QA',
                            'category': 'toner' if pid == 1 else 'ampoule', 'verification_status': 'verified'},
                'product_version': 'v1', 'ingredients_raw': '정제수', 'ingredients': [], 'functional_tags': tags,
                'functional_check_status': status}
    report = overlap_report([fact(1, tag('FT01', '미백'), 'registered'), fact(2, [], 'unconfirmed')])
    result = {'analysis_type': 'routine', 'routine_type': 'main', 'routine_report': report,
              'rule_version': '0.3.0', 'data_version': 'QA', 'created_at': 'QA'}
    request = Request({'type': 'http', 'scheme': 'http', 'server': ('testserver', 80), 'path': '/analysis/1', 'headers': [], 'router': app.router})
    part = folds(templates.env.get_template('features/analysis/result.html').render(result=result, request=request))
    assert '제품 1개에서만 확인된 기능성' in part and '무엇이 겹치나요?' not in part
    assert part.count('✓ 등록</span>') == 1 and '? 확인 전' not in part
    assert part.count('<img') == 1 and 'alt="QA 제품 1"' in part  # 등록된 제품 사진만
    assert '등록 여부를 아직 확인하지 못한 제품: 앰플' in part


def test_mobile_shared_ingredients_come_first_with_where_they_are():
    """전성분 비교: 모든 제품에 든 성분은 이름만, 일부에만 든 성분은 기능성부터 어느 제품인지 보인다. 제외 제품은 세지 않는다."""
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
    part = html.split('class="routine-shared"', 1)[1].split('제품별 전성분', 1)[0]
    chips, dots = part.split('일부 제품에 함께 든 성분', 1)
    assert '제품 3개에 모두 든 성분' in chips and '<li>정제수</li>' in chips and '판테놀' not in chips
    assert dots.index('아데노신') < dots.index('판테놀') and '혼자성분' not in part and '정제수' not in dots
    assert dots.count('●') == 4 and '>토너 · 선케어</span>' in dots and '>토너 · 앰플</span>' in dots
    assert '<span class="shared-excluded">클렌저 <small>분석 제외</small></span>' in part and '클렌저 ·' not in part
    assert '<details class="routine-full-list">' in html  # 제품별 전성분은 눌러야 보인다


def test_version_and_time_are_not_shown_to_users():
    html = render_all(tag())
    assert '분석 시각' not in html and '규칙 0.2.0' not in html and 'version-note' not in html
    source = templates.env.loader.get_source(templates.env, 'features/analysis/compare.html')[0]
    assert 'version-note' not in source and '{{ result.created_at' not in source  # 제품 간 비교도 같다
