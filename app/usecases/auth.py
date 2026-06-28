from app.core.errors import ConflictError, NotFoundError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import User
from app.repositories.users import UserRepository
from app.schemas.auth import RegisterRequest, TokenResponse


class AuthUseCase:
    """Бизнес-логика управления пользователями и сессиями доступа"""

    def __init__(self, user_repo: UserRepository) -> None:
        self._user_repo = user_repo

    async def register_user(self, request: RegisterRequest) -> User:
        """Регистрирует нового пользователя, предварительно хэшируя пароль"""
        # Проверяем, не занят ли email
        existing_user = await self._user_repo.get_by_email(request.email)
        if existing_user:
            raise ConflictError(f"Пользователь с email {request.email} уже существует")

        # Хэшируем чистый пароль и создаем ORM-модель
        hashed_pwd = hash_password(request.password)
        new_user = User(
            email=request.email,
            password_hash=hashed_pwd,
            role="user"  # Роль по умолчанию
        )

        # Передаем репозиторию для физической записи в SQLite
        return await self._user_repo.create(new_user)

    async def login_user(self, email: str, plain_password: str) -> TokenResponse:
        """Аутентифицирует пользователя и генерирует сессионный JWT-токен"""
        user = await self._user_repo.get_by_email(email)
        if not user:
            raise UnauthorizedError("Неверный email или пароль")

        # Проверяем соответствие пароля хэшу
        if not verify_password(plain_password, user.password_hash):
            raise UnauthorizedError("Неверный email или пароль")

        # Формируем payload для JWT
        token_data = {
            "sub": str(user.id),
            "role": user.role
        }
        
        access_token = create_access_token(data=token_data)
        return TokenResponse(access_token=access_token)

    async def get_user_profile(self, user_id: int) -> User:
        """Возвращает ORM-объект пользователя для отображения профиля"""
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("Пользователь не найден")
        return user