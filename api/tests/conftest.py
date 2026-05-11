from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.db.models
from app.api.deps import get_session
from app.core.settings import get_settings
from app.db.base import Base
from main import create_app


@pytest.fixture
async def test_session() -> AsyncGenerator[AsyncSession]:
    """Provide an AsyncSession per test with automatic table setup and cleanup."""
    settings = get_settings()
    engine = create_async_engine(settings.database_test_url, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
        await session.rollback()

    async with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(text(f"TRUNCATE TABLE {table.name} CASCADE"))

    await engine.dispose()


@pytest.fixture
def app(test_session):
    """Create test application with DB session override."""
    application = create_app()

    async def override_get_session() -> AsyncGenerator[AsyncSession]:
        yield test_session

    application.dependency_overrides[get_session] = override_get_session
    return application


@pytest.fixture
def client():
    """Sync test client for tests that don't need a database."""
    from fastapi.testclient import TestClient

    application = create_app()
    with TestClient(application) as c:
        yield c


@pytest.fixture
async def async_client(app) -> AsyncGenerator[AsyncClient]:
    """Async test client with DB session override."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.fixture
def test_settings(monkeypatch):
    """Override settings for testing."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setenv("DEBUG", "true")

    get_settings.cache_clear()
    return get_settings()
