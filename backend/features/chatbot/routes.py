"""이브 챗봇 JSON API (명세서 §5.2). `/api/eve/chat`과 `/api/chat`은 같은 처리."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse

from backend.common.auth import get_current_user_id
from backend.common.db import get_db
from backend.features.chatbot import service
from backend.features.chatbot.schemas import ChatRequest, ChatResponse, HealthResponse

router = APIRouter(tags=["chatbot"])

OFF_BODY = {"error": {"code": "CHATBOT_DISABLED", "message": "이브가 지금은 쉬고 있어요. 잠시 후 다시 열게요."}}


@router.get("/api/health", response_model=HealthResponse, summary="이브 챗봇 상태 (명세서 §5.2.3)")
def health():
    return {"ok": True, "chatbot_mode": service.chatbot_mode(),
            "data_version": service.load_mock().get("data_version", "")}


@router.post("/api/eve/chat", response_model=ChatResponse, summary="이브 챗봇 질문 (명세서 §5.2.2)")
@router.post("/api/chat", response_model=ChatResponse, include_in_schema=False)
def eve_chat(req: ChatRequest, db: Session = Depends(get_db), user_id: int | None = Depends(get_current_user_id)):
    if service.chatbot_mode() == "off":
        return JSONResponse(status_code=503, content=OFF_BODY)
    reply_to_dict = req.reply_to.model_dump() if req.reply_to else None
    return service.answer(req.message, req.conversation_id, db=db, user_id=user_id,
                          product_id=req.product_id, compare_product_id=req.compare_product_id,
                          target_product_id=req.target_product_id, base_product_id=req.base_product_id,
                          reply_to=reply_to_dict,
                          history=req.history, page=req.page, vanity_product_ids=req.vanity_product_ids)
