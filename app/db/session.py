from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

# Формируем асинхронную строку подключения к SQLite
DATABASE_URL = f"sqlite+aiosqlite:///{settings.sqlite_path}"

# Создаем асинхронный движок (engine)
engine = create_async_engine(
    DATABASE_URL,
    echo=False, 
)

# Создаем фабрику асинхронных сессий для взаимодействия с БД
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)