import json
import logging
import re
from typing import Any

import trafilatura
from pydantic_ai import Agent, RunContext

from app.agents.base import AgentContext
from app.core.exceptions import ExternalServiceError

logger = logging.getLogger(__name__)


def _extract_json_ld_recipe(html: str) -> str | None:
    """Try to extract JSON-LD Recipe schema from HTML."""
    pattern = re.compile(
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        re.DOTALL | re.IGNORECASE,
    )
    for match in pattern.finditer(html):
        try:
            data = json.loads(match.group(1))
            # Handle @graph wrapper
            if isinstance(data, dict) and "@graph" in data:
                data = data["@graph"]
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and item.get("@type") in ("Recipe", ["Recipe"]):
                        return json.dumps(item, indent=2)
            elif isinstance(data, dict) and data.get("@type") in ("Recipe", ["Recipe"]):
                return json.dumps(data, indent=2)
        except (json.JSONDecodeError, TypeError) as exc:
            logger.debug("Failed to parse JSON-LD block: %s", exc)
            continue
    return None


def register_web_tools(agent: Agent[AgentContext, Any]) -> None:
    """Register web-related tools on an agent."""

    @agent.tool
    async def web_fetch(ctx: RunContext[AgentContext], url: str) -> str:
        """Fetch a recipe page and return its extracted content (not raw HTML)."""
        try:
            response = await ctx.deps.http_client.get(
                url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; souffle-api/1.0)"},
                follow_redirects=True,
            )
            response.raise_for_status()
            html = response.text
        except Exception as e:
            raise ExternalServiceError("web_fetch", str(e)) from e

        # Try JSON-LD first — most compact and structured
        json_ld = _extract_json_ld_recipe(html)
        if json_ld:
            return f"[JSON-LD Recipe Data]\n{json_ld}"

        # Fall back to trafilatura content extraction
        extracted = trafilatura.extract(
            html,
            include_tables=True,
            include_comments=False,
            favor_precision=True,
            url=url,
        )
        if extracted:
            return extracted

        # Last resort: trafilatura baseline
        _body, text, _length = trafilatura.baseline(html)
        if text:
            return text[:50000]

        return "Could not extract content from the page."
