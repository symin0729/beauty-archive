"""이브 40문항 회귀 시험 (15 보고서 6-3 ③). 관리: M

J 문제지(golden_set_qa.csv)와 M 시험 조건(golden_v1.json)의 40문항을 돌려, 답을 기준 파일과 비교해요.
- 요금 없음: Gemini를 부르지 않아요. 라우터는 J가 기대한 도구를 고른다고 가정하고(가짜 라우터),
  문장 다듬기는 실패시켜 항상 규칙 답(템플릿)이 나와요. 그래서 같은 코드면 답이 항상 같아요.
- 답이 바뀌면 어느 문항이 어떻게 바뀌었는지 보여 줘요. "맞다·틀리다"가 아니라 "바뀌었다"만 알려요.
- 의도한 변화면 기준 파일을 새로 저장해요:
      EVE_SNAPSHOT_UPDATE=1 python -m pytest tests/features/chatbot/test_golden_regression.py
- 한계: Gemini가 실제로 도구를 잘 고르는지, Gemini 문장이 어떤지는 보지 않아요(실모델 시험 run_eval.py의 일).
"""

import importlib.util
import json
import os
from pathlib import Path

import pytest

from backend.common.db import SessionLocal
from backend.features.chatbot import service
from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot.tools import search_my_vanity
from backend.features.chatbot.validators import output_guard
from tests.real_db import requires_real_db

ROOT = Path(__file__).resolve().parents[3]
SNAPSHOT = Path(__file__).with_name("eve_golden_snapshot.json")

# 가짜 라우터가 이동 질문에 고를 화면: J 문제지 must_include의 "이동 버튼 1개(…)" 괄호 안 → navigate_to key
NAV_KEY_OF = {"내 화장대": "my_vanity", "루틴 분석": "routine_analysis", "제품 담기": "search"}


def _load_items() -> list[dict]:
    spec = importlib.util.spec_from_file_location("eve_run_eval", ROOT / "tools/eve_eval/run_eval.py")
    run_eval = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run_eval)
    active, _ = run_eval.load_items()
    return active


def _fake_args(item: dict) -> dict:
    tool = item["expect_tool"]
    if tool == "navigate_to":
        place = item["must_include"].split("(")[-1].rstrip(")")
        return {"key": NAV_KEY_OF[place]}
    if tool == "search_my_vanity":
        return {"ingredient": "나이아신아마이드"}
    if tool == "get_product_ingredients":
        return {"product_name": ""}
    return {}


def _summary(body: dict) -> dict:
    """비교할 값만 남겨요. 시간·대화 번호처럼 매번 바뀌는 값은 뺐어요."""
    return {
        "answer_class": body["answer_class"],
        "intent": body.get("intent"),
        "answer": body["answer"],
        "actions": [a.get("url") or a.get("label") for a in body.get("actions") or []],
        "must_say": body.get("must_say") or [],
    }


def _run_all(monkeypatch) -> dict:
    items = _load_items()
    current: dict = {}
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "regression-test")  # 진짜 호출은 아래에서 모두 막아요
    monkeypatch.setattr(usage, "allow_question", lambda *a: True)
    monkeypatch.setattr(usage, "count_call", lambda *a: True)
    monkeypatch.setattr(search_my_vanity, "vanity_product_ids",
                        lambda db, uid: (list(search_my_vanity.DEMO_VANITY_PRODUCT_IDS), "user"))
    # 로컬 DB에 시험 기록을 남기지 않아요.
    monkeypatch.setattr(output_guard, "save_violations", lambda *a, **kw: None)
    monkeypatch.setattr(service, "save_route_log", lambda *a, **kw: None)

    def no_render(*a, **kw):
        raise gemini_client.GeminiError("회귀 시험: 문장 다듬기 끔")

    def no_call(*a, **kw):
        raise AssertionError("회귀 시험에서는 Gemini를 부르면 안 돼요")

    monkeypatch.setattr(gemini_client, "render", no_render)
    monkeypatch.setattr(gemini_client, "_call", no_call)
    db = SessionLocal()
    try:
        for item in items:
            choice = {"tool": item["expect_tool"], "args": _fake_args(item)}
            monkeypatch.setattr(gemini_client, "route", lambda m, _c=choice, **kw: (
                _c, gemini_client.GeminiReply(text="{}", model="regression-fake-router")))
            body = service.answer(item["message"], None, db=db, user_id=None, product_id=item.get("product_id"),
                                  compare_product_id=item.get("compare_product_id"))
            current[str(item["id"])] = {"message": item["message"], **_summary(body)}
    finally:
        db.close()
    return current


def _diff(saved: dict, current: dict) -> list[str]:
    lines = []
    for qid in sorted(set(saved) | set(current), key=int):
        before, after = saved.get(qid), current.get(qid)
        if before is None or after is None:
            lines.append(f"{qid}번: {'새 문항' if before is None else '빠진 문항'}")
            continue
        for key in after:
            if before.get(key) != after[key]:
                lines.append(f"{qid}번 {after['message']!r} · {key}\n  전: {before.get(key)!r}\n  후: {after[key]!r}")
    return lines


@requires_real_db
def test_golden_40_answers_match_snapshot(monkeypatch):
    current = _run_all(monkeypatch)
    assert len(current) == 40, "J 문제지 활성 문항은 40개예요 (15번 제외)"
    if os.getenv("EVE_SNAPSHOT_UPDATE") == "1" or not SNAPSHOT.exists():
        SNAPSHOT.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        pytest.skip(f"기준 파일을 새로 저장했어요: {SNAPSHOT.name}. 내용을 확인한 뒤 다시 실행해 주세요.")
    saved = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    changes = _diff(saved, current)
    assert not changes, (
        "이브 답이 기준과 달라졌어요. 의도한 변화면 EVE_SNAPSHOT_UPDATE=1 로 다시 저장해 주세요.\n\n"
        + "\n".join(changes))
