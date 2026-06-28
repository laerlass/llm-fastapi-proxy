from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Схема запроса к большой языковой модели (LLM)"""

    prompt: str = Field(..., description="Основной текст запроса к ИИ")
    system: Optional[str] = Field(
        None, description="Необязательная системная инструкция для модели"
    )
    max_history: int = Field(
        10,
        ge=0,
        le=50,
        description="Сколько последних сообщений из истории брать в контекст",
    )
    temperature: float = Field(
        0.7,
        ge=0.0,
        le=2.0,
        description="Параметр креативности модели (от 0.0 до 2.0)",
    )


class ChatResponse(BaseModel):
    """Схема ответа от языковой модели"""

    answer: str


class MessageResponse(BaseModel):
    """Схема для отображения отдельного сообщения в истории диалогов"""

    id: int
    role: str  # 'user' или 'assistant'
    content: str
    created_at: datetime

    class Config:
        from_attributes = True