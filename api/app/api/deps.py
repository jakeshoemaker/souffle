from collections.abc import AsyncGenerator

import httpx
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import Settings, get_settings
from app.db.base import get_session_factory
from app.db.recipe_repository import RecipeRepository


class Dependencies:
    """Factory for application dependencies."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._http_client: httpx.AsyncClient | None = None

    @property
    def settings(self) -> Settings:
        return self._settings

    async def get_http_client(self) -> httpx.AsyncClient:
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(
                timeout=30.0,
                follow_redirects=True,
                headers={"User-Agent": "souffle-api/1.0"},
            )
        return self._http_client

    async def close(self) -> None:
        if self._http_client is not None:
            await self._http_client.aclose()
            self._http_client = None


_deps: Dependencies | None = None


def get_deps() -> Dependencies:
    global _deps
    if _deps is None:
        _deps = Dependencies(get_settings())
    return _deps


async def get_http_client() -> AsyncGenerator[httpx.AsyncClient]:
    """FastAPI dependency for HTTP client."""
    deps = get_deps()
    yield await deps.get_http_client()


def get_settings_dep() -> Settings:
    """FastAPI dependency for settings."""
    return get_settings()


async def get_session() -> AsyncGenerator[AsyncSession]:
    """FastAPI dependency for database session."""
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


def get_recipe_repository(
    session: AsyncSession = Depends(get_session),
) -> RecipeRepository:
    """FastAPI dependency for recipe repository."""
    return RecipeRepository(session)
