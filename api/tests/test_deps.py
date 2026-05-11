import pytest

from app.api.deps import Dependencies, get_deps


def test_dependencies_singleton():
    """get_deps returns same instance."""
    d1 = get_deps()
    d2 = get_deps()
    assert d1 is d2


def test_dependencies_has_settings():
    """Dependencies exposes settings."""
    deps = get_deps()
    assert deps.settings.app_name == "souffle-api"


@pytest.mark.asyncio
async def test_http_client_created(test_settings):
    """HTTP client is created on demand."""
    deps = Dependencies(test_settings)
    client = await deps.get_http_client()
    assert client is not None
    assert client.timeout.connect == 30.0
    await deps.close()


@pytest.mark.asyncio
async def test_http_client_reused(test_settings):
    """HTTP client is reused across calls."""
    deps = Dependencies(test_settings)
    c1 = await deps.get_http_client()
    c2 = await deps.get_http_client()
    assert c1 is c2
    await deps.close()
