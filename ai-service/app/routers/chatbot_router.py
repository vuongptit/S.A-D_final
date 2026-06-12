from fastapi import APIRouter

from app.models.schemas import ChatRequest
from app.services.rag_service import chat

router = APIRouter(prefix="/api/chatbot", tags=["chatbot"])


@router.post("")
def chatbot(request: ChatRequest):
    return chat(request.user_id, request.message)
