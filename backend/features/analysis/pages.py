"""분석·비교는 실행 후 저장된 결과 주소로 이동한다."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session
from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.common.templates import render
from backend.common.errors import AppError
from backend.features.analysis import service, repository
from backend.features.products import service as products_service
from backend.features.vanity import service as vanity_service
from backend.config import ROUTINE_TYPES, ROUTINE_STEPS
from urllib.parse import quote
import re


def _is_safe_internal_url(url: str | None) -> bool:
    """오픈 리다이렉트 방지: 내부 상대 경로만 허용."""
    if not url:
        return False
    return url.startswith("/") and not url.startswith("//") and not url.startswith("/\\")


router = APIRouter(include_in_schema=False)


@router.get("/analysis")
def analysis_home(request: Request, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    """통합 분석 탭의 [루틴 분석]: 루틴을 고르고 사용자가 실행할 때만 분석한다."""
    from backend.features.products import service as product_service
    ids = []
    for value in request.query_params.getlist("selected"):
        if value.isdigit() and int(value) not in ids:
            ids.append(int(value))
    context = vanity_service.get_vanity(db, user_id)
    context["selected_compare_products"] = product_service.get_summaries(db, ids[:3])
    return render(request, "features/analysis/home.html", context)


@router.post("/analysis/routine")
def analyze(routine_type: str = Form(...), user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    result = service.analyze_routine(db, user_id, routine_type)
    return RedirectResponse(f"/analysis/{result['analysis_id']}", status_code=303)


@router.get("/replace")
def replace_page(request: Request, routine_type: str | None = None, category: str | None = None,
                 user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    """S-02-1 교체할 제품 고르기 (화면설계서 8-11): ① 루틴 ② 바꿀 단계(제품이 있는 단계만) → 둘 다 고르면
    검색(/search?purpose=replace&routine_type=&category=)으로 보낸다. 화면(replace.html)은 H 담당 (요청 M-17)."""
    norm_rt = vanity_service.normalize_routine_type(routine_type) if routine_type else None
    context = {**vanity_service.get_vanity(db, user_id),
               "routine_type": norm_rt if (norm_rt in ROUTINE_TYPES or norm_rt == "main") else None}
    selected = next((r for r in context["routines"] if r["routine_type"] in (routine_type, norm_rt)), None)
    if selected and selected["count"] >= 2 and category in ROUTINE_STEPS:
        return RedirectResponse(f"/search?purpose=replace&routine_type={routine_type}&category={quote(category)}", status_code=303)
    return render(request, "features/analysis/replace.html", context)


@router.post("/analysis/replace")
def analyze_replace(routine_type: str = Form(...), category: str = Form(...), new_product_id: int = Form(...),
                    user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    """검색 카드의 "이 제품으로 바꿔 분석하기" → 4-9 계산·저장 → 결과 주소로."""
    result = service.analyze_replace(db, user_id, routine_type, category, new_product_id)
    return RedirectResponse(f"/analysis/{result['analysis_id']}", status_code=303)


def _enrich_functional_ingredients(report: dict, itags: dict[int, list[tuple[str, str]]]) -> None:
    if not report:
        return
    ov = report.get("functional_overlap") or {}
    groups = ov.get("groups") or []
    prods = report.get("products") or []
    # 저장 당시 제품 번호와 무관하게 화면에는 루틴 단계 순서로 표시해요.
    order = {category: index for index, category in enumerate(ROUTINE_STEPS)}
    product_order = {p["product"]["product_id"]: order.get(p["product"].get("category"), len(order)) for p in prods}
    for group in groups:
        group["product_ids"] = sorted(group.get("product_ids") or [], key=lambda pid: product_order.get(pid, len(order)))
    ing_map = {iid: [fname for _, fname in funcs] for iid, funcs in itags.items()}
    for g in groups:
        fname = g.get("function_name")
        pids = g.get("product_ids") or []
        if not g.get("ingredients"):
            items = []
            for p in prods:
                pid = p["product"]["product_id"]
                if pid in pids:
                    for ing in p.get("ingredients", []):
                        if ing.get("is_functional_ingredient"):
                            iid = ing.get("ingredient_id")
                            if fname in ing_map.get(iid, []):
                                items.append({"standard_name": ing.get("raw_ingredient_name"), "product_ids": [pid]})
            g["ingredients"] = items


@router.get("/analysis/{analysis_id}")
def analysis_result(request: Request, analysis_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    res = service.get_result(db, "analysis", user_id, analysis_id)
    # 예전 기록은 다시 계산하지 않고 현재 출처 링크만 별도로 제공해요.
    product_sources = {}
    for report_name in ("routine_report", "replaced_report"):
        for item in (res.get(report_name) or {}).get("products", []):
            pid = item["product"]["product_id"]
            if "source" not in item and pid not in product_sources:
                try:
                    product_sources[pid] = products_service.get_product_facts(db, pid).get("source")
                except AppError as exc:
                    if exc.code != "PRODUCT_NOT_FOUND":
                        raise
    itags = repository.select_ingredient_tags(db)
    _enrich_functional_ingredients(res.get("routine_report"), itags)
    _enrich_functional_ingredients(res.get("replaced_report"), itags)
    raw_back = request.query_params.get("back_url")
    from_param = request.query_params.get("from")
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "history":
        back_url = "/history"
    elif from_param == "home":
        back_url = "/home"
    elif from_param and _is_safe_internal_url(from_param):
        back_url = from_param
    else:
        back_url = "/analysis"
    return render(request, "features/analysis/result.html", {"result": res, "back_url": back_url, "product_sources": product_sources})


@router.post("/compare")
def compare(base_product_id: int = Form(...), product_ids: list[int] = Form([]), return_url: str | None = Form(None), user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    result = service.compare(db, user_id, base_product_id, product_ids)
    target = f"/compare/{result['comparison_id']}"
    if return_url and re.fullmatch(r"/analysis/[0-9]+", return_url):
        target += "?return_url=" + quote(return_url, safe="")
    return RedirectResponse(target, status_code=303)


@router.get("/compare/{comparison_id}")
def comparison_result(request: Request, comparison_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    return_url = request.query_params.get("return_url", "")
    raw_back = request.query_params.get("back_url")
    from_param = request.query_params.get("from")
    back_url = None
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "history":
        back_url = "/history"
    elif from_param == "home":
        back_url = "/home"
    return render(request, "features/analysis/compare.html", {
        "result": service.get_result(db, "comparison", user_id, comparison_id),
        "analysis_return_url": return_url if re.fullmatch(r"/analysis/[0-9]+", return_url) else None,
        "back_url": back_url,
    })


@router.get("/compare/{comparison_id}/download")
def comparison_download(request: Request, comparison_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    """본인이 저장한 비교 결과를 독립 HTML 표로 내려받는다."""
    result = service.get_result(db, "comparison", user_id, comparison_id)
    response = render(request, "features/analysis/comparison_download.html", {"result": result})
    response.headers["Content-Disposition"] = f'attachment; filename="beauty-archive-comparison-{comparison_id}.html"'
    response.headers["Cache-Control"] = "private, no-store"
    return response


@router.get("/history")
def history_page(request: Request, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    """S-04 내 기록: 루틴 분석·제품 간 비교 최근 50개."""
    items = service.list_history(db, user_id)
    return render(request, "features/analysis/history.html", {"items": items})


@router.post("/history/{kind}/{id}/delete")
def delete_history_page(
    request: Request,
    kind: str,
    id: int,
    confirmed: str | None = Form(None),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """기록 개별 삭제: confirmed 없으면 확인 화면, confirmed=yes면 삭제 후 /history로 이동."""
    if confirmed != "yes":
        service.get_result(db, kind, user_id, id)
        context = {
            "message": "이 기록을 삭제할까요? 삭제하면 다시 볼 수 없어요.",
            "action": f"/history/{kind}/{id}/delete",
            "confirm_label": "삭제",
            "hidden": [{"name": "confirmed", "value": "yes"}],
            "cancel_url": "/history",
        }
        return render(request, "common/components/confirm.html", context)
    service.delete_history_item(db, kind, user_id, id)
    return RedirectResponse("/history", status_code=303)
