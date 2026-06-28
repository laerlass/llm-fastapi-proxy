from typing import Sequence
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import ChatMessage


class ChatMessageRepository:
    """Репозиторий для управления историей диалогов с LLM"""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, message: ChatMessage) -> ChatMessage:
        """Сохраняет новое сообщение (роль и контент) в базу данных"""
        self._session.add(message)
        await self._session.commit()
        await self._session.refresh(message)
        return message

    async def get_recent_by_user(self, user_id: int, limit: int) -> Sequence[ChatMessage]:
        """
        Возвращает последние N сообщений пользователя,
        отсортированных по дате создания (в хронологическом порядке)
        """
        if limit <= 0:
            return []
            
        # Сначала берем самые свежие сообщения в обратном порядке
        query = (
            select(ChatMessage)
            .where(ChatMessage.user_id == user_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )
        result = await self._session.execute(query)
        recent_messages = result.scalars().all()
        
        # Разворачиваем список, чтобы история шла в правильном хронологическом порядке
        return recent_messages[::-1]

    async def delete_all_by_user(self, user_id: int) -> None:
        """Полностью удаляет всю историю сообщений конкретного пользователя"""
        query = delete(ChatMessage).where(ChatMessage.user_id == user_id)
        await self._session.execute(query)
        await self._session.commit()