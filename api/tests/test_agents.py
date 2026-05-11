import httpx
import pytest

from app.agents.base import AgentContext, create_agent


@pytest.mark.asyncio
async def test_agent_context_creation():
    """AgentContext can be created with http client."""
    async with httpx.AsyncClient() as client:
        ctx = await AgentContext.create(client)
        assert ctx.http_client is client


def test_create_agent_returns_agent(test_settings):  # noqa: ARG001
    """create_agent returns configured agent."""
    agent = create_agent(
        system_prompt="You are a test agent.",
        output_type=str,
    )
    assert agent is not None
    assert agent._system_prompts is not None


def test_recipe_agent_has_tools(test_settings):  # noqa: ARG001
    """Recipe agent has web_fetch tool registered."""
    from app.agents.recipe_agent import recipe_agent

    tool_names = [t.name for t in recipe_agent._function_toolset.tools.values()]
    assert "web_fetch" in tool_names
