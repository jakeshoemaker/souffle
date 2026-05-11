from app.core.exceptions import (
    AgentError,
    ExternalServiceError,
    NotFoundError,
    SouffleAPIError,
    ValidationError,
)


def test_base_exception_defaults():
    """SouffleAPIError has correct defaults."""
    exc = SouffleAPIError("Something went wrong")
    assert exc.message == "Something went wrong"
    assert exc.status_code == 500
    assert exc.details == {}


def test_not_found_error():
    """NotFoundError formats message correctly."""
    exc = NotFoundError("Recipe", "abc-123")
    assert exc.status_code == 404
    assert "Recipe" in exc.message
    assert "abc-123" in exc.message
    assert exc.details["resource"] == "Recipe"


def test_validation_error():
    """ValidationError has status 422."""
    exc = ValidationError("Invalid input", {"field": "name"})
    assert exc.status_code == 422
    assert exc.details["field"] == "name"


def test_external_service_error():
    """ExternalServiceError has status 502."""
    exc = ExternalServiceError("openrouter", "rate limited")
    assert exc.status_code == 502
    assert "openrouter" in exc.message


def test_agent_error():
    """AgentError includes agent name."""
    exc = AgentError("recipe_agent", "timeout")
    assert exc.status_code == 500
    assert "recipe_agent" in exc.message
    assert exc.details["agent"] == "recipe_agent"
