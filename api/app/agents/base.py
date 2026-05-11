from dataclasses import dataclass
from typing import Any

import httpx
from pydantic_ai import Agent
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from app.core.settings import get_settings


@dataclass
class AgentContext:
    """Shared context for all agents."""

    http_client: httpx.AsyncClient

    @classmethod
    async def create(cls, http_client: httpx.AsyncClient) -> AgentContext:
        return cls(http_client=http_client)


def _get_model() -> OpenRouterModel:
    """Create OpenRouter model with API key from settings."""
    settings = get_settings()
    if not settings.openrouter_api_key:
        raise ValueError("OPENROUTER_API_KEY is required")

    model_name = settings.default_model.removeprefix("openrouter:")
    return OpenRouterModel(
        model_name,
        provider=OpenRouterProvider(api_key=settings.openrouter_api_key.get_secret_value()),
    )


def create_agent(
    system_prompt: str,
    output_type: type = Any,
    model: OpenRouterModel | None = None,
) -> Agent[AgentContext, Any]:
    """Factory for creating agents with consistent configuration."""
    return Agent(
        model or _get_model(),
        deps_type=AgentContext,
        output_type=output_type,
        system_prompt=system_prompt,
    )
