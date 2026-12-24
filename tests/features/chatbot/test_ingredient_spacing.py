"""성분명 띄어쓰기 때문에 챗봇 답변 경로가 달라지지 않는지 확인해요."""

import csv
from pathlib import Path

import pytest
from sqlalchemy import text

from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot import service
from backend.features.chatbot.tools import search_my_vanity


@pytest.fixture
def catalog_db(db_session):
    """서비스와 같은 전체 성분 사전을 격리 DB에 넣어요."""
    path = Path(__file__).resolve().parents[3] / 'data/seed/ingredients.csv'
    with path.open(encoding='utf-8-sig', newline='') as source:
        rows = list(csv.DictReader(source))
    db = db_session()
    db.execute(text('INSERT INTO ingredient (ingredient_id,standard_name,english_name,aliases) VALUES (:id,:name,:english,:aliases)'), [
        {'id': int(row['ingredient_id']), 'name': row['standard_name'],
         'english': row.get('english_name') or None, 'aliases': row.get('aliases') or None}
        for row in rows
    ])
    db.commit()
    try:
        yield db, rows
    finally:
        db.close()


@pytest.mark.parametrize('mode', ['template', 'live'])
@pytest.mark.parametrize('spelling', [
    '나이아신 아마이드',
    '나이아신  아마이드',
    ' 나이아신 아마이드 ',
    '나이아신\t아마이드',
    '나이아신 아마이드?',
    ' 나이아신 아마이드? ',
])
def test_bare_ingredient_spacing_returns_identical_answer(client, db_session, monkeypatch, mode, spelling):
    """템플릿·live 모두 같은 표준 이름으로 되묻고 외부 모델을 호출하지 않아요."""
    with db_session() as db:
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name,english_name) VALUES (7,'나이아신아마이드','Niacinamide')"))
        db.commit()
    monkeypatch.setenv('CHATBOT_MODE', mode)
    monkeypatch.setenv('GEMINI_API_KEY', 'test-key')
    monkeypatch.setattr(usage, 'allow_question', lambda *a: True)

    def unexpected_call(*args, **kwargs):
        pytest.fail('성분명만 입력한 안내에서 외부 모델을 호출했어요.')

    monkeypatch.setattr(gemini_client, 'route', unexpected_call)
    monkeypatch.setattr(gemini_client, 'render', unexpected_call)
    original = client.post('/api/eve/chat', json={'message': '나이아신아마이드'})
    spaced = client.post('/api/eve/chat', json={'message': spelling})
    assert original.status_code == spaced.status_code == 200
    first, second = original.json(), spaced.json()
    for field in ('answer', 'answer_class', 'intent', 'facts', 'actions', 'mode'):
        assert second[field] == first[field]
    assert second['answer_class'] == 'ask_back'
    assert second['facts'] == {'ingredient': '나이아신아마이드'}


def test_extra_words_are_not_treated_as_a_bare_ingredient(client, db_session, monkeypatch):
    """질문 전체가 성분명일 때만 단독 성분 안내를 사용해요."""
    monkeypatch.setenv('CHATBOT_MODE', 'template')
    with db_session() as db:
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name) VALUES (7,'나이아신아마이드')"))
        db.commit()
    response = client.post('/api/eve/chat', json={'message': '나이아신 아마이드 비슷한 성분'})
    assert response.status_code == 200
    assert response.json()['answer_class'] != 'ask_back'


@pytest.mark.parametrize('message', [
    '내 화장대에 가짜향료성분 든 제품 찾아줘',
    '향료료 역할 알려줘',
    '합성향료 몇 번째 성분이에요?',
])
def test_short_names_do_not_match_inside_unregistered_names(db_session, message):
    """두 글자 성분도 미등록 긴 이름이나 오타 속에서 부분 일치로 확정하지 않아요."""
    with db_session() as db:
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name,aliases) VALUES (23,'향료','향로')"))
        db.commit()
        assert search_my_vanity.find_ingredient_in_text(db, message) is None


def test_all_catalog_names_keep_their_answer_when_spacing_changes(catalog_db, monkeypatch, record_property):
    """전체 seed의 한글명·영문명·별칭에 같은 표기 변형 검사를 적용해요."""
    db, rows = catalog_db
    # 동일한 사전을 사용해 반복 비교해요. 조회·라우팅은 실제 코드를 사용해요.
    names = search_my_vanity.load_ingredient_names(db)
    monkeypatch.setattr(search_my_vanity, 'load_ingredient_names', lambda _db: names)
    spellings = {name.strip() for row in rows
                 for field in ('standard_name', 'english_name', 'aliases')
                 for name in (row.get(field) or '').split('|') if name.strip()}
    comparisons = 0
    for spelling in sorted(spellings):
        original = service.keyword_item(spelling, db, None, None, None, None)
        assert original is not None, spelling
        compact = ''.join(spelling.split())
        middle = max(1, len(compact) // 2)
        variants = {
            compact,
            compact[:middle] + ' ' + compact[middle:],
            compact[:middle] + '  ' + compact[middle:],
            compact[:middle] + '\t' + compact[middle:],
            '  ' + spelling + '  ',
            compact[:middle] + ' ' + compact[middle:] + '?',
        }
        for variant in variants:
            actual = service.keyword_item(variant, db, None, None, None, None)
            assert actual == original, f'{spelling!r} → {variant!r}'
            comparisons += 1
    record_property('ingredients', len(rows))
    record_property('spellings', len(spellings))
    record_property('comparisons', comparisons)


def test_ingredient_spacing_in_search_definition_and_order_questions(guest_client, catalog_db, monkeypatch, record_property):
    """여러 성분을 실제 질문 문장에 넣어도 띄어쓰기별 답·조회 결과가 같아요."""
    db, rows = catalog_db
    monkeypatch.setenv('CHATBOT_MODE', 'template')
    names = search_my_vanity.load_ingredient_names(db)
    monkeypatch.setattr(search_my_vanity, 'load_ingredient_names', lambda _db: names)
    selected_names = {'나이아신아마이드', '판테놀', '아데노신', '레티놀', '알부틴', '글리세린', '향료', '살리실릭애씨드'}
    selected = [row for row in rows if row['standard_name'] in selected_names]
    assert len(selected) == len(selected_names)
    db.execute(text("INSERT INTO product (product_id,goods_no,product_name,brand,category,functional_check_status,ingredients_raw,verification_status) VALUES (90001,'qa-spacing','QA 가짜 제품','QA','toner','unconfirmed',:raw,'verified')"),
               {'raw': ', '.join(row['standard_name'] for row in selected)})
    for order, row in enumerate(selected, start=1):
        db.execute(text("INSERT INTO product_ingredient VALUES (90001,:order,:name,:id,'mapped')"),
                   {'order': order, 'name': row['standard_name'], 'id': int(row['ingredient_id'])})
    db.commit()
    assert guest_client.post('/api/vanity', json={'product_id': 90001}).status_code == 201
    questions = [
        ('내 화장대에 {} 든 제품 찾아줘', {}, 'vanity_ingredient_search'),
        ('{} 역할 알려줘', {}, 'ingredient_purpose'),
        ('{} 몇 번째 성분이에요?', {'product_id': 90001}, 'product_ingredients'),
    ]
    comparisons = 0
    for row in selected:
        spellings = {name.strip() for field in ('standard_name', 'english_name', 'aliases')
                     for name in (row.get(field) or '').split('|') if name.strip()}
        for spelling in sorted(spellings):
            for question, context, intent in questions:
                first = guest_client.post('/api/eve/chat', json={'message': question.format(spelling), **context})
                assert first.status_code == 200
                expected = first.json()
                assert expected['intent'] == intent, (spelling, question, expected)
                compact = ''.join(spelling.split())
                middle = max(1, len(compact) // 2)
                for gap in (' ', '  ', '\t'):
                    variant = compact[:middle] + gap + compact[middle:]
                    response = guest_client.post('/api/eve/chat', json={'message': question.format(variant), **context})
                    assert response.status_code == 200
                    actual = response.json()
                    for field in ('answer', 'answer_class', 'intent', 'facts', 'actions'):
                        assert actual[field] == expected[field], (spelling, question, variant, field)
                    comparisons += 1
    record_property('sentence_comparisons', comparisons)
