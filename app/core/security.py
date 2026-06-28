from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.errors import UnauthorizedError

# Настраиваем контекст для безопасного хэширования паролей через Bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Хеширует чистый пароль пользователя с использованием соли."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет соответствие чистого пароля его хэшу из базы данных."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Генерирует сессионный JWT access token.
    В payload записываются sub (ID пользователя), role, iat и exp.
    """
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.access_token_expire_minutes)
        
    # Добавляем стандартные JWT claims (утверждения)
    to_encode.update({
        "exp": int(expire.timestamp()),
        "iat": int(now.timestamp())
    })
    
    # Кодируем токен с использованием нашего секретного ключа и алгоритма
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_alg)
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """
    Декодирует JWT-токен и валидирует его подпись и срок действия.
    В случае ошибки выбрасывает доменное исключение UnauthorizedError.
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
        return payload
    except JWTError:
        # Бизнес-слой не должен зависеть от библиотечных ошибок, 
        # поэтому переводим её в нашу доменную ошибку
        raise UnauthorizedError("Не удалось валидировать токен доступа или его срок истек")