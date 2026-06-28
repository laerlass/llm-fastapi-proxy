from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User


class UserRepository:
    """Репозиторий для управления данными пользователей в SQLite"""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Возвращает пользователя по его уникальному ID"""
        return await self._session.get(User, user_id)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Возвращает пользователя по его Email"""
        query = select(User).where(User.email == email)
        result = await self._session.execute(query)
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        """Сохраняет нового пользователя в базу данных"""
        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user