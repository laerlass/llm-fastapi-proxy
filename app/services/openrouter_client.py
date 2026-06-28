from typing import Dict, List
import httpx

from app.core.config import settings
from app.core.errors import ExternalServiceError


class OpenRouterClient:
    """Асинхронный клиент для взаимодействия с API OpenRouter LLM"""

    def __init__(self) -> None:
        self._base_url = settings.openrouter_base_url
        self._api_key = settings.openrouter_api_key
        self._model = settings.openrouter_model

    async def get_chat_completion(
        self, messages: List[Dict[str, str]], temperature: float
    ) -> str:
        """
        Отправляет контекст диалога в OpenRouter и возвращает текстовый ответ модели.
        В случае сетевых или HTTP-ошибок выбрасывает ExternalServiceError.
        """
        # Формируем обязательные по ТЗ заголовки
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "HTTP-Referer": settings.openrouter_site_url,
            "X-Title": settings.openrouter_app_name,
            "Content-Type": "application/json",
        }

        # Формируем тело запроса согласно спецификации OpenRouter/OpenAI
        payload = {
            "model": self._model,
            "messages": messages,
            "temperature": temperature,
        }

        # Используем асинхронный клиент HTTPX для отправки запроса
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self._base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=60.0,  # Модели ИИ могут отвечать долго, ставим надежный таймаут
                )

                # Если HTTP-статус не 2xx, выбрасываем исключение
                if response.status_code != 200:
                    raise ExternalServiceError(
                        f"OpenRouter вернул ошибку сервера: Статус {response.status_code}, Тело: {response.text}"
                    )

                # Парсим JSON-структуру ответа
                response_data = response.json()
                return response_data["choices"][0]["message"]["content"]

            except httpx.HTTPError as exc:
                # Перехватываем любые сетевые проблемы (таймауты, обрывы связи)
                raise ExternalServiceError(
                    f"Ошибка сети при обращении к OpenRouter: {str(exc)}"
                ) from exc
            except (KeyError, IndexError) as exc:
                # Обрабатываем случай, если структура ответа неожиданно изменилась
                raise ExternalServiceError(
                    f"Некорректный формат ответа от API OpenRouter: {str(exc)}"
                ) from exc