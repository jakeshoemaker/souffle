from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.models.base import BaseSchema, TimestampMixin


class RecipeBase(BaseSchema):
    """Shared recipe fields."""

    title: str
    description: str | None = None
    prep_time_minutes: int | None = None
    cook_time_minutes: int | None = None
    servings: int | None = None
    ingredients: list[str]
    instructions: list[str]
    source_url: str | None = None


class RecipeImportRequest(BaseSchema):
    """API request body for /recipes/import — just a URL."""

    url: str = Field(..., description="URL to scrape recipe from")


class RecipeCreate(RecipeBase):
    """Input to the repository's create() — actual recipe fields."""

    pass


class RecipeUpdate(BaseSchema):
    """Update recipe fields (all optional for partial updates)."""

    title: str | None = None
    description: str | None = None
    prep_time_minutes: int | None = None
    cook_time_minutes: int | None = None
    servings: int | None = None
    ingredients: list[str] | None = None
    instructions: list[str] | None = None


class RecipeResponse(RecipeBase, TimestampMixin):
    """Public API contract."""

    id: UUID
    created_at: datetime
    updated_at: datetime | None = None
