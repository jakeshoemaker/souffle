from typing import Any


class SouffleAPIError(Exception):
    """Base exception for souffle-api."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class NotFoundError(SouffleAPIError):
    def __init__(self, resource: str, identifier: Any) -> None:
        super().__init__(
            message=f"{resource} with id '{identifier}' not found",
            status_code=404,
            details={"resource": resource, "identifier": str(identifier)},
        )


class ValidationError(SouffleAPIError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=422, details=details)


class ExternalServiceError(SouffleAPIError):
    """Error when external service (LLM, web scraping) fails."""

    def __init__(self, service: str, message: str) -> None:
        super().__init__(
            message=f"External service error: {service} - {message}",
            status_code=502,
            details={"service": service},
        )


class AgentError(SouffleAPIError):
    """Error during agent execution."""

    def __init__(self, agent_name: str, message: str) -> None:
        super().__init__(
            message=f"Agent '{agent_name}' failed: {message}",
            status_code=500,
            details={"agent": agent_name},
        )
