"""질문 표현과 후속 대화가 달라도 조회 대상과 의도를 보존해요."""
import pytest
from sqlalchemy import text
from backend.features.chatbot import service


@pytest.fixture
def question_db(db_session):
    with db_session() as db:
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name) VALUES (1,'나이아신아마이드'),(2,'살리실릭애씨드')"))
        db.execute(text("INSERT INTO product (product_id,goods_no,product_name,brand,category,functional_check_status,ingredients_raw,verification_status) VALUES (90002,'qa-conversation','QA 가짜 대화 제품','QA','toner','unconfirmed','나이아신아마이드','verified')"))
        db.execute(text("INSERT INTO product_ingredient VALUES (90002,1,'나이아신아마이드',1,'mapped')"))
        db.commit()
        yield db


@pytest.mark.parametrize('question', [
    '나이아신아마이드가 뭐야?', '나이아신 아마이드가 뭔가요?',
    '나이아신아마이드는 뭐예요?', '나이아신아마이드 역할 알려줘',
])
def test_definition_paraphrases(question_db, question):
    expected = service.keyword_item('나이아신아마이드 역할 알려줘', question_db, None, None, None, None)
    assert service.keyword_item(question, question_db, None, None, None, None) == expected


@pytest.mark.parametrize('prefix', ['내 제품에', '내  제품에', '내\t제품에', '내 제품 중', '내 제품  중'])
def test_vanity_question_whitespace(question_db, prefix):
    expected = service.keyword_item('내 화장대에 나이아신아마이드 든 제품 찾아줘', question_db, None, None, None, None)
    assert service.keyword_item(prefix + ' 나이아신아마이드 든 제품 찾아줘', question_db, None, None, None, None) == expected


@pytest.mark.parametrize('question', [
    '나이아신아마이드랑 살리실릭애씨드가 뭐야?',
    '나이아신 아마이드랑 살리실릭 애씨드가 뭐야?',
    '나이아신 아마이드와 살리실릭 애씨드가 뭐야?',
    '나이아신 아마이드랑 살리실릭 애씨드 차이가 뭐야?',
])
def test_ambiguous_follow_up_keeps_both_ingredients(question_db, question):
    item = service.follow_up_ingredient_item(question_db, None, '나이아신아마이드', [{'role': 'user', 'text': question}])
    assert item['answer_class'] == 'ask_back'
    assert set(item['facts']['candidates']) == {'나이아신아마이드', '살리실릭애씨드'}


EMPTY = [{'role': 'user', 'text': '내 화장대에 나이아신아마이드 든 제품 찾아줘'},
         {'role': 'assistant', 'text': '화장대에 담긴 제품이 없어요.'}]


@pytest.mark.parametrize('question', ['담았어', '넣었어요', '추가했어'])
def test_resume_immediate_acknowledgement(question):
    assert service.resume_after_add(question, EMPTY) == EMPTY[0]['text']


@pytest.mark.parametrize('question', ['담았어. 살리실릭애씨드 역할 알려줘', '추가했어. 비교해줘', '담았어. 향료 있어?'])
def test_resume_does_not_replace_new_question(question):
    assert service.resume_after_add(question, EMPTY) is None


def test_resume_does_not_reopen_old_topic():
    history = EMPTY + [{'role': 'user', 'text': '성분 사전 어디서 봐?'},
                       {'role': 'assistant', 'text': '탐색에서 확인해 주세요.'}]
    assert service.resume_after_add('담았어', history) is None


@pytest.mark.parametrize('history', [[], [
    {'role': 'user', 'text': '나이아신아마이드 역할 알려줘'},
    {'role': 'assistant', 'text': '성분 사전에서 확인할 수 있어요.'},
    {'role': 'user', 'text': '화장대 화면 어디 있어?'},
    {'role': 'assistant', 'text': '아래 화장대 탭을 눌러 주세요.'},
]])
def test_follow_up_never_borrows_ingredient_from_an_old_topic(question_db, history):
    assert service.follow_up_ingredient_item(question_db, None, '나이아신아마이드', history) is None


@pytest.mark.parametrize('question', ['그거 내 화장대에 있어?', '그 성분 든 내 제품 찾아줘', '그럼 내 화장대에서도 찾아줄래?'])
def test_follow_up_paraphrases_through_api(guest_client, question_db, monkeypatch, question):
    client = guest_client
    assert client.post('/api/vanity', json={'product_id': 90002}).status_code == 201
    from backend.features.chatbot.llm import gemini_client, usage
    monkeypatch.setenv('CHATBOT_MODE', 'live')
    monkeypatch.setenv('GEMINI_API_KEY', 'test-key')
    monkeypatch.setattr(usage, 'allow_question', lambda *a: True)
    monkeypatch.setattr(usage, 'count_call', lambda *a: True)
    monkeypatch.setattr(gemini_client, 'route', lambda *a, **kw: (
        {'tool': 'search_my_vanity', 'args': {'ingredient': '나이아신아마이드'}},
        gemini_client.GeminiReply(text='{}', model='qa-mock')))
    # 외부 API를 호출하지 않고 실제 라우팅 이후의 조회·응답을 검사해요.
    def no_render(*args, **kwargs):
        raise gemini_client.GeminiError('QA 외부 호출 없음')
    monkeypatch.setattr(gemini_client, 'render', no_render)
    history = [{'role': 'user', 'text': '나이아신 아마이드가 뭔가요?'},
               {'role': 'assistant', 'text': '등록된 성분 정보를 확인했어요.'}]
    expected = client.post('/api/eve/chat', json={'message': '내 화장대에 나이아신아마이드 든 제품 찾아줘'}).json()
    assert expected['facts']['matched_products'] == 1
    response = client.post('/api/eve/chat', json={'message': question, 'history': history})
    assert response.status_code == 200
    for field in ('intent', 'facts', 'actions', 'answer_class'):
        assert response.json()[field] == expected[field]
