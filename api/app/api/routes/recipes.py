from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.agents.base import AgentContext
from app.agents.recipe_agent import recipe_agent
from app.api.deps import get_http_client, get_recipe_repository
from app.core.exceptions import NotFoundError
from app.db.recipe_repository import RecipeRepository
from app.models.recipe import RecipeCreate, RecipeImportRequest, RecipeResponse, RecipeUpdate
from app.models.responses import APIResponse, PaginatedResponse

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post(
    "/import",
    response_model=APIResponse[RecipeResponse],
    status_code=status.HTTP_201_CREATED,
)
async def import_recipe(
    payload: RecipeImportRequest,
    repo: RecipeRepository = Depends(get_recipe_repository),
    http_client: httpx.AsyncClient = Depends(get_http_client),
) -> APIResponse[RecipeResponse]:
    """Import a recipe from a URL using the recipe agent."""
    ctx = await AgentContext.create(http_client)
    try:
        result = await recipe_agent.run(f"Extract recipe from: {payload.url}", deps=ctx)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to extract recipe: {exc}",
        ) from exc

    recipe_data = RecipeCreate(
        title=result.output.title,
        description=result.output.description,
        prep_time_minutes=result.output.prep_time_minutes,
        cook_time_minutes=result.output.cook_time_minutes,
        servings=result.output.servings,
        ingredients=result.output.ingredients,
        instructions=result.output.instructions,
        source_url=payload.url,
    )
    created = await repo.create(recipe_data)
    return APIResponse(data=RecipeResponse.model_validate(created, from_attributes=True))


@router.get("/", response_model=PaginatedResponse[RecipeResponse])
async def list_recipes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    repo: RecipeRepository = Depends(get_recipe_repository),
) -> PaginatedResponse[RecipeResponse]:
    """List all recipes with pagination."""
    skip = (page - 1) * page_size
    recipes = await repo.get_all(skip=skip, limit=page_size)
    total = await repo.count()
    return PaginatedResponse(
        items=[RecipeResponse.model_validate(r, from_attributes=True) for r in recipes],
        total=total,
        page=page,
        page_size=page_size,
        has_more=(skip + len(recipes)) < total,
    )


@router.get("/{recipe_id}", response_model=APIResponse[RecipeResponse])
async def get_recipe(
    recipe_id: UUID,
    repo: RecipeRepository = Depends(get_recipe_repository),
) -> APIResponse[RecipeResponse]:
    """Get a recipe by ID."""
    recipe = await repo.get(recipe_id)
    if not recipe:
        raise NotFoundError("Recipe", str(recipe_id))
    return APIResponse(data=RecipeResponse.model_validate(recipe, from_attributes=True))


@router.patch("/{recipe_id}", response_model=APIResponse[RecipeResponse])
async def update_recipe(
    recipe_id: UUID,
    payload: RecipeUpdate,
    repo: RecipeRepository = Depends(get_recipe_repository),
) -> APIResponse[RecipeResponse]:
    """Update a recipe."""
    recipe = await repo.update(recipe_id, payload)
    if not recipe:
        raise NotFoundError("Recipe", str(recipe_id))
    return APIResponse(data=RecipeResponse.model_validate(recipe, from_attributes=True))


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipe(
    recipe_id: UUID,
    repo: RecipeRepository = Depends(get_recipe_repository),
) -> None:
    """Delete a recipe."""
    deleted = await repo.delete(recipe_id)
    if not deleted:
        raise NotFoundError("Recipe", str(recipe_id))
