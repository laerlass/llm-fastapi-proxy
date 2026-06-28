from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr


class UserPublic(BaseModel):
    """Публичные данные пользователя, безопасные для отправки клиенту"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
    created_at: datetime