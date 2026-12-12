"""분석·비교 JSON API. 화면과 같은 service를 호출한다."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.features.analysis import schemas, service

router = APIRouter(prefix='/api', tags=['분석·비교'])


@router.post('/analysis/routine', response_model=schemas.IntegratedResult)
def analyze(body: schemas.RoutineRequest, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.analyze_routine(db, user_id, body.routine_type)


@router.get('/analysis/{analysis_id}', response_model=schemas.IntegratedResult)
def analysis(analysis_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.get_result(db, 'analysis', user_id, analysis_id)


@router.post('/compare', response_model=schemas.ComparisonResult, status_code=201)
def compare(body: schemas.CompareRequest, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.compare(db, user_id, body.base_product_id, body.product_ids)


@router.get('/compare/{comparison_id}', response_model=schemas.ComparisonResult)
def comparison(comparison_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.get_result(db, 'comparison', user_id, comparison_id)
