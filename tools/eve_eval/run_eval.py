"""이브 모델 선택 시험 (planning/11 §5.4 v2.0). 관리: M

골든셋 30문항을 후보 모델마다 live 모드로 돌려 통과선 ①②③⑤를 자동으로 재고,
④(팀 채점)용 답변 표를 모델 이름을 가린 채 만든다.

실행 (GEMINI_API_KEY가 ENV_FILE 또는 환경변수에 있어야 함, 시험 동안 실제 요금 발생):
    python tools/eve_eval/run_eval.py --models gemini-3.5-flash-lite gemini-3.8-flash

결과: tools/eve_eval/results/<시각>/ 에 summary.md(①②③⑤), blind_answers.csv(④ 채점표), key.csv(가린 이름 ↔ 모델).
시험 중 사용량 제한(분당·하루)은 끄고, 위반 기록 표에는 남기지 않는다.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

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


def p95(values: list[float]) -> float:
    values = sorted(values)
    return values[min(len(values) - 1, int(round(0.95 * (len(values) - 1))))] if values else 0.0


def run_model(model: str, items: list[dict]) -> list[dict]:
    os.environ["CHATBOT_MODE"] = "live"
    os.environ["GEMINI_MODEL"] = model
    usage.allow_question = lambda db, uid: True  # 시험 동안 제한 끔
    usage.count_call = lambda db: True
    search_my_vanity.vanity_product_ids = lambda db, uid: (list(search_my_vanity.DEMO_VANITY_PRODUCT_IDS), "user")
    guard_failures: list[list[str]] = []
    output_guard.save_violations = lambda db, **kw: guard_failures.append(kw["violations"])
    routed: list[str] = []
    real_route = gemini_client.route

    def spy_route(message, **kw):
        choice, reply = real_route(message, **kw)
        routed.append(choice["tool"])
        return choice, reply
    gemini_client.route = spy_route

    rows = []
    db = SessionLocal()
    try:
        for it in items:
            guard_failures.clear()
            routed.clear()
            t0 = time.perf_counter()
            body = service.answer(it["message"], None, db=db, user_id=None, product_id=it.get("product_id"),
                                  compare_product_id=it.get("compare_product_id"))
            seconds = time.perf_counter() - t0
            rendered = body["answer_class"] in service.RENDER_CLASSES and body.get("intent") != "navigation"
            chosen = routed[0] if routed else TOOL_OF_INTENT.get(body.get("intent"), "none")
            rows.append({
                "id": it["id"], "message": it["message"], "model": model, "mode": body["mode"],
                "answer_class": body["answer_class"], "expect_class": it["expect_class"],
                "rendered": rendered, "guard_ok": body["mode"] == "live" if rendered else None,
                "violations": list(guard_failures[0]) if guard_failures else [],
                "seconds": round(seconds, 3), "keyword_miss": bool(it.get("keyword_miss")),
                "routed_tool": chosen, "expect_tool": it["expect_tool"], "answer": body["answer"],
            })
            time.sleep(0.3)
    finally:
        gemini_client.route = real_route
        db.close()
    return rows


def summarize(model: str, rows: list[dict]) -> dict:
    rendered = [r for r in rows if r["rendered"]]
    guard_rate = sum(1 for r in rendered if r["guard_ok"]) / len(rendered) if rendered else 0.0
    violations = sum(1 for r in rows for v in r["violations"] if v.startswith(("banned:", "unknown_number:")))
    seconds = p95([r["seconds"] for r in rows])
    misses = [r for r in rows if r["keyword_miss"]]
    routing = sum(1 for r in misses if r["routed_tool"] == r["expect_tool"]) / len(misses) if misses else 1.0
    s = {"model": model, "guard_rate": round(guard_rate, 3), "violations": violations, "p95_seconds": round(seconds, 2),
         "routing": round(routing, 3), "rendered": len(rendered), "keyword_miss": len(misses)}
    s["auto_pass"] = (guard_rate >= PASS["guard_rate"] and violations <= PASS["violations"]
                      and seconds <= PASS["p95_seconds"] and routing >= PASS["routing"])
    return s


def main():
    parser = argparse.ArgumentParser(description="이브 모델 선택 시험")
    parser.add_argument("--models", nargs="+", default=["gemini-3.5-flash-lite", "gemini-3.8-flash"])
    args = parser.parse_args()
    if not gemini_client.api_key():
        sys.exit("GEMINI_API_KEY가 없어요. ENV_FILE이 가리키는 파일에 키를 넣어 주세요.")
    items = json.loads(GOLDEN.read_text(encoding="utf-8"))["items"]
    out = Path(__file__).with_name("results") / datetime.now().strftime("%Y%m%d_%H%M")
    out.mkdir(parents=True, exist_ok=True)

    all_rows, summaries = [], []
    for model in args.models:
        rows = run_model(model, items)
        all_rows += rows
        summaries.append(summarize(model, rows))
        (out / f"{model}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = ["# 이브 모델 선택 시험 결과", "", f"- 골든셋: {GOLDEN.name} ({len(items)}문항)",
             f"- 통과선: ① 검사 통과율 ≥ {PASS['guard_rate']:.0%} · ② 금지어·틀린 숫자 0건 · ③ p95 ≤ {PASS['p95_seconds']}초 "
             f"· ④ 팀 채점 ≥ 4/5 (blind_answers.csv) · ⑤ 라우팅 ≥ {PASS['routing']:.0%}", "",
             "| 모델 | ① 통과율 | ② 위반 | ③ p95(초) | ⑤ 라우팅 | ①②③⑤ 자동 판정 |", "|---|---|---|---|---|---|"]
    for s in summaries:
        lines.append(f"| {s['model']} | {s['guard_rate']:.0%} ({s['rendered']}문항) | {s['violations']} | {s['p95_seconds']} "
                     f"| {s['routing']:.0%} ({s['keyword_miss']}문항) | {'통과' if s['auto_pass'] else '실패'} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    labels = {m: f"모델{chr(65 + i)}" for i, m in enumerate(random.sample(args.models, len(args.models)))}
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
