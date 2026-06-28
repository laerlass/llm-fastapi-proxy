from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import (
    ConflictError,
    ExternalServiceError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.core.security import decode_access_token
from app.db.session import AsyncSessionLocal
from app.repositories.chat_messages import ChatMessageRepository
from app.repositories.users import UserRepository
from app.services.openrouter_client import OpenRouterClient
from app.usecases.auth import AuthUseCase
from app.usecases.chat import ChatUseCase

# Настраиваем схему авторизации для Swagger (указываем эндпоинт, который будет выдавать токен)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Зависимость для предоставления асинхронной сессии базы данных на каждый запрос"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_user_repository(session: AsyncSession = Depends(get_db_session)) -> UserRepository:
    """Зависимость для создания UserRepository"""
    return UserRepository(session)


def get_chat_repository(session: AsyncSession = Depends(get_db_session)) -> ChatMessageRepository:
    """Зависимость для создания ChatMessageRepository"""
    return ChatMessageRepository(session)


def get_openrouter_client() -> OpenRouterClient:
    """Зависимость для создания OpenRouterClient"""
    return OpenRouterClient()


def get_auth_usecase(user_repo: UserRepository = Depends(get_user_repository)) -> AuthUseCase:
    """Зависимость для создания AuthUseCase"""
    return AuthUseCase(user_repo)


def get_chat_usecase(
    chat_repo: ChatMessageRepository = Depends(get_chat_repository),
    client: OpenRouterClient = Depends(get_openrouter_client),
) -> ChatUseCase:
    """Зависимость для создания ChatUseCase"""
    return ChatUseCase(chat_repo, client)


async def get_current_user_id(token: str = Depends(oauth2_scheme)) -> int:
    """
    Зависимость для проверки JWT-токена и извлечения ID текущего пользователя.
    Используется для защиты эндпоинтов.
    """
    payload = decode_access_token(token)
    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Некорректный токен: отсутствует идентификатор пользователя",
        )
    return int(user_id_str)


def handle_domain_errors(exc: Exception) -> None:
    """
    Утилита для перевода доменных ошибок UseCase-слоя в HTTP-исключения FastAPI.
    Вызывается в блоках try-except внутри роутеров.
    """
    if isinstance(exc, UnauthorizedError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
    elif isinstance(exc, ForbiddenError):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    elif isinstance(exc, NotFoundError):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    elif isinstance(exc, ConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    elif isinstance(exc, ExternalServiceError):
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    else:
        # Если прилетела неизвестная системная ошибка, прокидываем её дальше как 500
        raise exc