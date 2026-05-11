from pydantic import BaseModel

from app.agents.base import create_agent
from app.agents.tools.web import register_web_tools


class Recipe(BaseModel):
    """Structured recipe output."""

    title: str
    description: str | None = None
    prep_time_minutes: int | None = None
    cook_time_minutes: int | None = None
    servings: int | None = None
    ingredients: list[str]
    instructions: list[str]
    source_url: str | None = None


RECIPE_SYSTEM_PROMPT = """You are a recipe extraction assistant.

Given a URL, use the web_fetch tool to retrieve the page content, then extract
the recipe information into a structured format.

Extract:
- Title
- Description (brief summary)
- Prep time and cook time (in minutes)
- Number of servings
- List of ingredients
- Step-by-step instructions

If information is not available, leave it as null."""


recipe_agent = create_agent(
    system_prompt=RECIPE_SYSTEM_PROMPT,
    output_type=Recipe,
)

register_web_tools(recipe_agent)
