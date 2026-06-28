from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Схема входящих данных для регистрации нового пользователя"""

    email: EmailStr
    password: str = Field(
        ...,
        min_length=6,
        max_length=50,
        description="Пароль должен содержать от 6 до 50 символов",
    )


class TokenResponse(BaseModel):
    """Схема ответа сервера с успешным JWT-токеном доступа"""

    access_token: str
    token_type: str = "bearer"