from pydantic import SecretStr


def test_settings_loads_defaults(test_settings):
    """Settings loads with correct defaults."""
    assert test_settings.app_name == "souffle-api"
    assert test_settings.api_prefix == "/api/v1"
    assert test_settings.environment == "development"


def test_settings_secret_str(test_settings):
    """API key is stored as SecretStr."""
    assert isinstance(test_settings.openrouter_api_key, SecretStr)
    assert test_settings.openrouter_api_key.get_secret_value() == "test-key"


def test_settings_singleton(test_settings):  # noqa: ARG001
    """get_settings returns cached instance."""
    from app.core.settings import get_settings

    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2
