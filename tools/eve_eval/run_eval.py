"""이브 모델 선택 시험 (planning/11 §5.4 v2.0). 관리: M

J CSV의 활성 문항을 후보 모델마다 live 모드로 돌려 통과선 ①②③⑤를 자동으로 재고,
④(팀 채점)용 답변 표를 모델 이름을 가린 채 만든다.

실행 (GEMINI_API_KEY가 ENV_FILE 또는 환경변수에 있어야 함, 시험 동안 실제 요금 발생):
    python tools/eve_eval/run_eval.py --models gemini-3.5-flash-lite gemini-3.8-flash
    python tools/eve_eval/run_eval.py --models gemini-3.5-flash-lite --thinking-levels MINIMAL LOW

결과: tools/eve_eval/results/<시각>/ 에 summary.md(①②③⑤), blind_answers.csv(④ 채점표), key.csv(가린 이름 ↔ 모델).
시험 중 사용량 제한(분당·하루)은 끄고, 위반 기록 표에는 남기지 않는다.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.common.db import SessionLocal  # noqa: E402
from backend.features.chatbot import service  # noqa: E402
from backend.features.chatbot.llm import gemini_client, usage  # noqa: E402
from backend.features.chatbot.tools import search_my_vanity  # noqa: E402
from backend.features.chatbot.validators import output_guard  # noqa: E402

GOLDEN = Path(__file__).with_name("golden_v1.json")
PASS = {"guard_rate": 0.95, "violations": 0, "p95_seconds": 2.5, "routing": 0.90}
TOOL_OF_INTENT = {"vanity_ingredient_search": "search_my_vanity", "product_compare": "compare_products",
                  "sensitive_check": "get_product_ingredients", "product_ingredients": "get_product_ingredients",
                  "product_lookup_fail": "get_product_ingredients", "navigation": "navigate_to",
                  "out_of_scope": "none", None: "none"}


def load_items(config_path: Path = GOLDEN) -> tuple[list[dict], list[dict]]:
    """J 문제지와 M 시험 조건을 번호로 연결한다. 원본 질문·기대값은 바꾸지 않는다."""
    config = json.loads(config_path.read_text(encoding="utf-8"))
    with (ROOT / config["questions_file"]).open(encoding="utf-8-sig", newline="") as f:
        questions = list(csv.DictReader(f))
    conditions = config["items"]
    question_ids = [int(q["no"]) for q in questions]
    condition_ids = [c["id"] for c in conditions]
    if (len(set(question_ids)) != len(question_ids)
            or len(set(condition_ids)) != len(condition_ids)
            or set(question_ids) != set(condition_ids)):
        raise ValueError("J 문제지와 M 시험 조건의 번호가 중복되거나 서로 달라요.")
    by_id = {c["id"]: c for c in conditions}
    intent_tools = {
        "vanity_ingredient_search": "search_my_vanity", "product_compare": "compare_products",
        "navigation": "navigate_to", "sensitive_skin": "get_product_ingredients",
        "origin": "none", "exact_amount": "none", "clinical_efficacy": "none",
        "technology": "none", "concept_explain": "none", "purchase_advice": "none",
        **{name: "get_product_ingredients" for name in (
            "oil_presence", "fragrance_status", "allergen25", "functional_status",
            "order_question", "ingredient_purpose", "pregnancy", "seborrheic_derm",
            "folliculitis", "product_lookup_fail", "combination", "acne")},
    }
    active, skipped = [], []
    for q in questions:
        condition = by_id[int(q["no"])]
        item = {**q, **condition, "message": q["question"], "expect_class": q["expected_answer_class"]}
        if not condition.get("enabled", True):
            skipped.append(item)
            continue
        tools = {intent_tools[name] for name in q["expected_intent"].split("+")}
        if len(tools) != 1:
            raise ValueError(f"{q['no']}번의 기대 도구를 하나로 정할 수 없어요.")
        item["expect_tool"] = tools.pop()
        active.append(item)
    return active, skipped


def p95(values: list[float]) -> float:
    values = sorted(values)
    return values[min(len(values) - 1, int(round(0.95 * (len(values) - 1))))] if values else 0.0


def run_model(model: str, items: list[dict], thinking_level: str | None = None) -> list[dict]:
    run_name = f"{model}__{thinking_level.lower()}" if thinking_level else model
    old_env = {key: os.environ.get(key) for key in
               ("CHATBOT_MODE", "GEMINI_MODEL", "GEMINI_THINKING_LEVEL", "GEMINI_TEMPERATURE")}
    original = (usage.allow_question, usage.count_call, search_my_vanity.vanity_product_ids, output_guard.save_violations)
    os.environ["CHATBOT_MODE"] = "live"
    os.environ["GEMINI_MODEL"] = model
    # 운영 설정이 비교 시험의 고정 조건에 섞이지 않게 해요.
    os.environ.pop("GEMINI_THINKING_LEVEL", None)
    os.environ["GEMINI_TEMPERATURE"] = "0.1"
    usage.allow_question = lambda db, uid: True  # 시험 동안 제한 끔
    usage.count_call = lambda db: True
    search_my_vanity.vanity_product_ids = lambda db, uid: (list(search_my_vanity.DEMO_VANITY_PRODUCT_IDS), "user")
    guard_failures: list[list[str]] = []
    output_guard.save_violations = lambda db, **kw: guard_failures.append(kw["violations"])
    routed: list[str] = []
    route_args: list[dict] = []
    real_call = gemini_client._call
    api_calls = []

    def spy_call(*args, **kwargs):
        if thinking_level is not None:
            kwargs["thinking_level"] = thinking_level
        try:
            reply = real_call(*args, **kwargs)
        except gemini_client.GeminiError as exc:
            api_calls.append({"error": str(exc)})
            raise
        api_calls.append({"model": reply.model, "text": reply.text,
                          "token_in": reply.token_in, "token_out": reply.token_out,
                          "token_thoughts": reply.token_thoughts, "token_cached": reply.token_cached,
                          "token_total": reply.token_total, "thinking_level": thinking_level})
        return reply

    gemini_client._call = spy_call
    real_keyword = service.keyword_item
    keyword_misses = []

    def spy_keyword(*args, **kwargs):
        item = real_keyword(*args, **kwargs)
        keyword_misses.append(item is None)
        return item

    service.keyword_item = spy_keyword
    real_route = gemini_client.route

    def spy_route(message, **kw):
        choice, reply = real_route(message, **kw)
        routed.append(choice["tool"])
        route_args.append(choice["args"])
        return choice, reply
    gemini_client.route = spy_route

    rows = []
    db = SessionLocal()
    try:
        for it in items:
            guard_failures.clear()
            routed.clear()
            route_args.clear()
            keyword_misses.clear()
            api_calls.clear()
            t0 = time.perf_counter()
            body = service.answer(it["message"], None, db=db, user_id=None, product_id=it.get("product_id"),
                                  compare_product_id=it.get("compare_product_id"))
            seconds = time.perf_counter() - t0
            rendered = body["answer_class"] in service.RENDER_CLASSES and body.get("intent") != "navigation"
            keyword_miss = bool(keyword_misses and keyword_misses[0])
            chosen = routed[0] if routed else ("router_failed" if keyword_miss else TOOL_OF_INTENT.get(body.get("intent"), "none"))
            rows.append({
                "id": it["id"], "message": it["message"], "model": run_name, "requested_model": model,
                "thinking_level": thinking_level, "temperature": 0.1, "mode": body["mode"],
                "answer_class": body["answer_class"], "expect_class": it["expect_class"],
                "rendered": rendered, "guard_ok": body["mode"] == "live" if rendered else None,
                "violations": list(guard_failures[0]) if guard_failures else [],
                "seconds": round(seconds, 3), "keyword_miss": keyword_miss, "api_calls": list(api_calls),
                "expected_intent": it["expected_intent"], "must_include": it["must_include"],
                "must_not": it["must_not"], "demo_expected_value": it["demo_expected_value"],
                "routed_tool": chosen, "routed_args": route_args[0] if route_args else {},
                "expect_tool": it["expect_tool"], "answer": body["answer"],
                "facts": body.get("facts", {}), "must_say": body.get("must_say", []),
                "answer_class_match": body["answer_class"] == it["expect_class"],
            })
            print(f"{run_name}: {it['id']}번 완료 ({seconds:.2f}초, {body['mode']})", flush=True)
            time.sleep(0.3)
    finally:
        gemini_client._call = real_call
        service.keyword_item = real_keyword
        gemini_client.route = real_route
        db.close()
        usage.allow_question, usage.count_call, search_my_vanity.vanity_product_ids, output_guard.save_violations = original
        for key, value in old_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return rows


def summarize(model: str, rows: list[dict]) -> dict:
    rendered = [r for r in rows if r["rendered"]]
    guard_rate = sum(1 for r in rendered if r["guard_ok"]) / len(rendered) if rendered else 0.0
    violations = sum(1 for r in rows for v in r["violations"] if v.startswith(("banned:", "unknown_number:")))
    seconds = p95([r["seconds"] for r in rows])
    misses = [r for r in rows if r["keyword_miss"]]
    routing = sum(1 for r in misses if r["routed_tool"] == r["expect_tool"]) / len(misses) if misses else None
    s = {"model": model, "guard_rate": round(guard_rate, 3), "violations": violations, "p95_seconds": round(seconds, 2),
         "routing": round(routing, 3) if routing is not None else None, "rendered": len(rendered), "keyword_miss": len(misses)}
    s["auto_pass"] = (guard_rate >= PASS["guard_rate"] and violations <= PASS["violations"]
                      and seconds <= PASS["p95_seconds"] and routing is not None and routing >= PASS["routing"])
    return s


def main():
    parser = argparse.ArgumentParser(description="이브 모델 선택 시험")
    parser.add_argument("--models", nargs="+", default=["gemini-3.5-flash-lite", "gemini-3.8-flash"])
    parser.add_argument("--thinking-levels", nargs="+", choices=["MINIMAL", "LOW", "MEDIUM", "HIGH"],
                        help="모델 하나의 추론 수준만 비교해요. Temperature는 0.1로 고정해요.")
    parser.add_argument("--dry-run", action="store_true", help="파일 연결만 확인해요. DB·Gemini 호출은 없어요.")
    args = parser.parse_args()
    if args.thinking_levels and len(args.models) != 1:
        parser.error("추론 수준 비교는 --models에 모델 하나만 지정해 주세요.")
    variants = [(model, level) for model in args.models for level in (args.thinking_levels or [None])]
    variant_names = [f"{model}__{level.lower()}" if level else model for model, level in variants]
    if len(set(variant_names)) != len(variant_names):
        parser.error("모델·설정을 중복 지정할 수 없어요.")
    items, skipped = load_items()
    if args.dry_run:
        print(f"문제지 연결 정상: 실행 {len(items)}문항, 제외 {len(skipped)}문항")
        print("시험 설정: " + ", ".join(variant_names) + " · Temperature 0.1")
        for item in skipped:
            print(f"제외 {item['id']}번: {item['reason']}")
        return
    if not gemini_client.api_key():
        sys.exit("GEMINI_API_KEY가 없어요. ENV_FILE이 가리키는 파일에 키를 넣어 주세요.")
    out = Path(__file__).with_name("results") / datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True, exist_ok=True)

    settings = {"temperature": 0.1, "request_budget_seconds": gemini_client.REQUEST_BUDGET_SECONDS,
                "variants": [{"name": name, "model": model, "thinking_level": level} for name, (model, level) in zip(variant_names, variants)]}
    (out / "trial_settings.json").write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
    all_rows, summaries = [], []
    for name, (model, level) in zip(variant_names, variants):
        rows = run_model(model, items, thinking_level=level)
        all_rows += rows
        summaries.append(summarize(name, rows))
        (out / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = ["# 이브 모델 선택 시험 결과", "", f"- 문제지: tests/features/chatbot/golden_set_qa.csv · 시험 조건: {GOLDEN.name}",
             f"- 실행 {len(items)}문항 · 제외 {len(skipped)}문항: " + "; ".join(f"{it['id']}번 {it['reason']}" for it in skipped),
             f"- 통과선: ① 검사 통과율 ≥ {PASS['guard_rate']:.0%} · ② 금지어·틀린 숫자 0건 · ③ p95 ≤ {PASS['p95_seconds']}초 "
             f"· ④ 팀 채점 ≥ 4/5 (blind_answers.csv) · ⑤ 라우팅 ≥ {PASS['routing']:.0%}", "",
             "| 모델 | ① 통과율 | ② 위반 | ③ p95(초) | ⑤ 라우팅 | ①②③⑤ 자동 판정 |", "|---|---|---|---|---|---|"]
    for s in summaries:
        routing_label = f"{s['routing']:.0%}" if s["routing"] is not None else "평가 불가"
        lines.append(f"| {s['model']} | {s['guard_rate']:.0%} ({s['rendered']}문항) | {s['violations']} | {s['p95_seconds']} "
                     f"| {routing_label} ({s['keyword_miss']}문항) | {'통과' if s['auto_pass'] else '실패'} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    labels = {m: f"모델{chr(65 + i)}" for i, m in enumerate(random.sample(variant_names, len(variant_names)))}
    blind = [r for r in all_rows if r["rendered"]]
    random.shuffle(blind)
    with open(out / "blind_answers.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["번호", "질문", "가린 이름", "답변", "자연스러움(1~5)", "이해도(1~5)", "채점자"])
        for n, r in enumerate(blind, 1):
            w.writerow([n, r["message"], labels[r["model"]], r["answer"], "", "", ""])
    with open(out / "key.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([["가린 이름", "모델"], *[[v, k] for k, v in labels.items()]])
    print("\n".join(lines))
    print(f"\n결과 폴더: {out}")


if __name__ == "__main__":
    main()
