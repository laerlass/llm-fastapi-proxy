from typing import List
from fastapi import APIRouter, Depends, status

from app.api.deps import get_chat_usecase, get_current_user_id, handle_domain_errors
from app.schemas.chat import ChatRequest, ChatResponse, MessageResponse
from app.usecases.chat import ChatUseCase

router = APIRouter(prefix="/chat", tags=["LLM Chat & History"])


@router.post("", response_model=ChatResponse)
async def ask_llm_endpoint(
    request: ChatRequest,
    current_user_id: int = Depends(get_current_user_id),
    chat_usecase: ChatUseCase = Depends(get_chat_usecase),
):
    """Отправка промпта в большую языковую модель с сохранением истории контекста"""
    try:
        return await chat_usecase.ask_llm(
            user_id=current_user_id, request=request
        )
    except Exception as exc:
        handle_domain_errors(exc)


@router.get("/history", response_model=List[MessageResponse])
async def get_chat_history_endpoint(
    current_user_id: int = Depends(get_current_user_id),
    chat_usecase: ChatUseCase = Depends(get_chat_usecase),
):
    """Получение хронологической истории сообщений текущего пользователя"""
    try:
        return await chat_usecase.get_history(user_id=current_user_id)
    except Exception as exc:
        handle_domain_errors(exc)


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def clear_chat_history_endpoint(
    current_user_id: int = Depends(get_current_user_id),
    chat_usecase: ChatUseCase = Depends(get_chat_usecase),
):
    """Полное удаление всей истории диалогов текущего пользователя"""
    try:
        await chat_usecase.clear_history(user_id=current_user_id)
    except Exception as exc:
        handle_domain_errors(exc)