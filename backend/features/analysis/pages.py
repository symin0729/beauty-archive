"""분석·비교는 실행 후 저장된 결과 주소로 이동한다."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session
from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.common.templates import render
from backend.features.analysis import service
from backend.features.vanity import service as vanity_service

router = APIRouter(include_in_schema=False)


@router.get("/analysis")
def analysis_home(request: Request, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    """통합 분석 탭: 루틴을 고르고 사용자가 실행할 때만 분석한다."""
    return render(request, "features/analysis/home.html", vanity_service.get_vanity(db, user_id))


@router.post("/analysis/routine")
def analyze(routine_type: str = Form(...), user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    result = service.analyze_routine(db, user_id, routine_type)
    return RedirectResponse(f"/analysis/{result['analysis_id']}", status_code=303)


@router.get("/analysis/{analysis_id}")
def analysis_result(request: Request, analysis_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    return render(request, "features/analysis/result.html", {"result": service.get_result(db, "analysis", user_id, analysis_id)})


@router.post("/compare")
def compare(base_product_id: int = Form(...), product_ids: list[int] = Form([]), user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    result = service.compare(db, user_id, base_product_id, product_ids)
    return RedirectResponse(f"/compare/{result['comparison_id']}", status_code=303)


@router.get("/compare/{comparison_id}")
def comparison_result(request: Request, comparison_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)) -> Response:
    return render(request, "features/analysis/compare.html", {"result": service.get_result(db, "comparison", user_id, comparison_id)})
