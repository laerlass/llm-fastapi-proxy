from typing import List
from app.db.models import ChatMessage
from app.repositories.chat_messages import ChatMessageRepository
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.openrouter_client import OpenRouterClient


class ChatUseCase:
    """Бизнес-логика ведения контекстных диалогов с LLM"""

    def __init__(
        self, chat_repo: ChatMessageRepository, openrouter_client: OpenRouterClient
    ) -> None:
        self._chat_repo = chat_repo
        self._openrouter_client = openrouter_client

    async def ask_llm(self, user_id: int, request: ChatRequest) -> ChatResponse:
        """Формирует контекст, делает запрос к ИИ и логирует переписку в БД"""
        # 1. Извлекаем историю сообщений из базы данных
        history = await self._chat_repo.get_recent_by_user(
            user_id=user_id, limit=request.max_history
        )

        # 2. Собираем массив сообщений для API OpenRouter
        messages_payload = []

        # Если передан системный промпт, он всегда идет самым первым
        if request.system:
            messages_payload.append({"role": "system", "content": request.system})

        # Добавляем исторический контекст диалога
        for msg in history:
            messages_payload.append({"role": msg.role, "content": msg.content})

        # Добавляем текущий свежий запрос пользователя
        messages_payload.append({"role": "user", "content": request.prompt})

        # 3. Сохраняем запрос пользователя в локальную БД SQLite
        user_msg = ChatMessage(
            user_id=user_id, role="user", content=request.prompt
        )
        await self._chat_repo.create(user_msg)

        # 4. Вызываем клиент OpenRouter для отправки запроса в сеть
        ai_answer_text = await self._openrouter_client.get_chat_completion(
            messages=messages_payload, temperature=request.temperature
        )

        # 5. Сохраняем ответ искусственного интеллекта в локальную БД SQLite
        assistant_msg = ChatMessage(
            user_id=user_id, role="assistant", content=ai_answer_text
        )
        await self._chat_repo.create(assistant_msg)

        return ChatResponse(answer=ai_answer_text)

    async def get_history(self, user_id: int) -> List[ChatMessage]:
        """Возвращает полную или ограниченную историю сообщений для API"""
        # Для эндпоинта истории отдадим последние 50 сообщений
        return await self._chat_repo.get_recent_by_user(user_id=user_id, limit=50)

    async def clear_history(self, user_id: int) -> None:
        """Команда на полную очистку истории диалогов текущего пользователя"""
        await self._chat_repo.delete_all_by_user(user_id=user_id)