"""분석·비교 JSON API. 화면과 같은 service를 호출한다."""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.features.analysis import schemas, service

router = APIRouter(prefix='/api', tags=['분석·비교'])


@router.post('/analysis/routine', response_model=schemas.IntegratedResult)
def analyze(body: schemas.RoutineRequest, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.analyze_routine(db, user_id, body.routine_type)


@router.post('/analysis/replace', response_model=schemas.IntegratedResult)
def analyze_replace(body: schemas.ReplaceRequest, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    """4-9 루틴 분석 #1·#2·#3. 실제 루틴은 바꾸지 않는다."""
    return service.analyze_replace(db, user_id, body.routine_type, body.category, body.new_product_id)


@router.get('/analysis/{analysis_id}', response_model=schemas.IntegratedResult)
def analysis(analysis_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.get_result(db, 'analysis', user_id, analysis_id)


@router.post('/compare', response_model=schemas.ComparisonResult, status_code=201)
def compare(body: schemas.CompareRequest, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.compare(db, user_id, body.base_product_id, body.product_ids)


@router.get('/compare/{comparison_id}', response_model=schemas.ComparisonResult)
def comparison(comparison_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.get_result(db, 'comparison', user_id, comparison_id)


@router.get('/history', response_model=schemas.HistoryResponse)
def get_history(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return {"items": service.list_history(db, user_id)}


@router.delete('/history/{kind}/{id}', status_code=204)
def delete_history_item(kind: str, id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    service.delete_history_item(db, kind, user_id, id)
    return Response(status_code=204)
