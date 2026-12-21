"""위젯이 실제 API·사용자가 고른 제품·저장된 비교 주소를 이어 주는지 확인해요."""
import shutil
import subprocess
from pathlib import Path

import pytest

from backend.features.chatbot import service


def test_default_mode_uses_actual_data(monkeypatch):
    monkeypatch.delenv('CHATBOT_MODE', raising=False)
    assert service.chatbot_mode() == 'live'
    monkeypatch.setenv('CHATBOT_MODE', 'invalid')
    assert service.chatbot_mode() == 'live'


def test_widget_api_selection_and_navigation():
    node = shutil.which('node')
    if not node:
        pytest.skip('위젯 JavaScript 확인에는 Node가 필요해요.')
    source = (Path(__file__).resolve().parents[3] / 'frontend/common/components/eve_widget.html').read_text()
    # 실제 함수들을 실행해 요청 본문과 실패 시 처리, 이동 주소를 확인해요.
    parts = [
        source[source.index('  var NAV_PATHS'):source.index('  var TEXT')],
        source[source.index('  function navOf'):source.index('  function formatEveText')],
        source[source.index('  function currentProductId'):source.index('  function loadMock')],
        source[source.index('  function resolveMode'):source.index('  /* ---- 한 번의 질문')],
    ]
    script = '''
const assert = require('node:assert/strict');
var EVE_CONFIG = {mode:'auto', apiUrl:'/api/eve/chat', timeoutMs:1000};
var TEXT = {network:'연결 실패', timeout:'시간 초과', rate:'요청 제한', off:'중지'};
var convId = 'test-conversation';
var location = {pathname:'/products/634'};
var loadMock = () => {throw new Error('예시로 돌아가면 안 돼요.');};
''' + '\n'.join(parts) + '''
(async () => {
  let sent;
  global.fetch = async (url, options) => {
    sent = {url, body:JSON.parse(options.body)};
    return {ok:true, json:async()=>({answer:'실제 비교 답변', conversation_id:'actual'})};
  };
  const answer = await getAnswer('원래 비교 질문', null, {compare_product_id:567});
  assert.equal(answer.answer, '실제 비교 답변');
  assert.equal(sent.url, '/api/eve/chat');
  assert.equal(sent.body.message, '원래 비교 질문');
  assert.equal(sent.body.product_id, 634);
  assert.equal(sent.body.compare_product_id, 567);
  await getAnswer('제품 성분 질문', null, {target_product_id:780});
  assert.equal(sent.body.target_product_id, 780);
  assert.equal(sent.body.page, 'product_detail');
  assert.deepEqual(sent.body.history, []);
  assert.deepEqual(sent.body.vanity_product_ids, []);
  global.fetch = async()=>{throw new Error('연결 실패');};
  assert.equal((await getAnswer('질문')).answer, TEXT.network);
  assert.equal(navOf({actions:[{type:'navigate',key:'compare',url:'/compare/42',label:'비교'}]}).href,'/compare/42');
  assert.equal(navOf({actions:[{type:'navigate',key:'compare',url:'/analysis#compare'}]}),null);
  assert.equal(navOf({actions:[{type:'navigate',key:'compare',url:'https://example.com/compare/42'}]}),null);
})().catch(e=>{console.error(e);process.exitCode=1;});
'''
    result = subprocess.run([node, '-e', script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_chat_request_schema_history_and_page():
    from backend.features.chatbot.schemas import ChatRequest

    # 기본값
    req = ChatRequest(message="질문")
    assert req.page is None
    assert req.history == []
    assert req.vanity_product_ids == []

    # 6턴 초과 입력 시 최근 6턴만 유지 및 300자 컷
    long_text = "a" * 500
    over_turns = [{"role": "user", "text": f"turn {i} " + long_text} for i in range(10)]
    req2 = ChatRequest(message="질문", page="vanity", history=over_turns, vanity_product_ids=[123, 456])
    assert req2.page == "vanity"
    assert len(req2.history) == 6
    assert req2.history[0]["text"].startswith("turn 4 ")
    assert len(req2.history[0]["text"]) == 300
    assert req2.vanity_product_ids == [123, 456]


def test_gemini_client_prompt_history_and_page(monkeypatch):
    import httpx
    from backend.features.chatbot.llm import gemini_client

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    captured = {}

    def fake_call(system, user, **kw):
        captured["system"] = system
        captured["user"] = user
        return gemini_client.GeminiReply(text='{"tool": "none", "args": {}}', model="test-model")

    monkeypatch.setattr(gemini_client, "_call", fake_call)

    # route 테스트
    history = [
        {"role": "user", "text": "나이아신아마이드 들어간 거 있어?"},
        {"role": "assistant", "text": "화장대 2개 제품에 있어요."},
    ]
    gemini_client.route("그럼 레티놀은?", has_screen_product=True, history=history, page="vanity")
    assert "<CURRENT_PAGE>vanity</CURRENT_PAGE>" in captured["user"]
    assert "<RECENT_CHAT_HISTORY>" in captured["user"]
    assert "- 사용자: 나이아신아마이드 들어간 거 있어?" in captured["user"]
    assert "- 이브: 화장대 2개 제품에 있어요." in captured["user"]

    # render 테스트
    monkeypatch.setattr(gemini_client, "_call", lambda system, user, **kw: gemini_client.GeminiReply(text="답변", model="test-model"))
    reply = gemini_client.render({"answer_class": "factual", "facts": {}}, "그럼 레티놀은?", history=history, page="product_detail")
    assert reply.text == "답변"


def test_unauthenticated_vanity_product_ids_fallback_in_service(db_session, monkeypatch):
    """비로그인 상태에서 세션 DB가 비어 있어도 vanity_product_ids가 넘어오면 그 ID로 화장대 조회."""
    from sqlalchemy import text
    from backend.features.chatbot.tools import search_my_vanity
    from backend.features.chatbot import service

    monkeypatch.setenv("CHATBOT_MODE", "template")

    with db_session() as db:
        db.execute(text("INSERT OR IGNORE INTO ingredient (ingredient_id, standard_name) VALUES (1, '나이아신아마이드')"))
        db.execute(text("INSERT OR IGNORE INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) VALUES (124, 'G124', '제품A', '브랜드A', '크림', 'registered'), (15, 'G15', '제품B', '브랜드B', '토너', 'registered')"))
        db.execute(text("INSERT OR IGNORE INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES (124, 1, '나이아신아마이드', 1, 'mapped')"))
        db.commit()

        # 1. 비로그인 + vanity_product_ids 없음 -> VANITY_EMPTY
        res_empty = service.answer("내 화장대에 나이아신아마이드 든 거 찾아줘", None, db=db, user_id=None, vanity_product_ids=[])
        assert res_empty["facts"]["vanity_count"] == 0
        assert "화장대에 담긴 제품이 없어요" in res_empty["answer"]

        # 2. 비로그인 + vanity_product_ids 있음 ([124, 15] 등 실제 DB에 있는 제품)
        demo_ids = [124, 15]
        res_with_ids = service.answer("내 화장대에 나이아신아마이드 든 거 찾아줘", None, db=db, user_id=None, vanity_product_ids=demo_ids)
        assert res_with_ids["facts"]["vanity_count"] == len(demo_ids)
        assert res_with_ids["facts"]["vanity_source"] == "client"

        # 3. 로그인 상태에서 DB에 화장대 제품이 있을 때 -> vanity_product_ids가 넘어와도 DB 목록이 우선
        class FakeResult:
            def scalars(self):
                class FakeScalars:
                    def all(self):
                        return [780]
                return FakeScalars()

        orig_execute = db.execute
        monkeypatch.setattr(
            db, "execute",
            lambda stmt, params=None: FakeResult() if params and params.get("uid") == 9999 else orig_execute(stmt, params)
        )
        ids, source = search_my_vanity.vanity_product_ids(db, user_id=9999, fallback_product_ids=[124, 15])
        assert ids == [780]
        assert source == "user"

