# ruff: noqa: E402
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.routes_auth import router as auth_router
from app.api.routes_chat import router as chat_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения.
    При старте автоматически генерирует таблицы в SQLite, если их нет.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    """Фабрика для сборки и конфигурации экземпляра приложения FastAPI"""
    app = FastAPI(
        title=settings.app_name,
        description="FastAPI service with JWT auth, SQLite, and OpenRouter LLM proxy",
        version="0.1.0",
        lifespan=lifespan,
    )

    @app.get("/health", tags=["Infrastructure"])
    async def health_check():
        return {"status": "healthy", "environment": settings.env}

    app.include_router(auth_router)
    app.include_router(chat_router)

    return app


app = create_app()