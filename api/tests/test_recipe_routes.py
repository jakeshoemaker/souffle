from uuid import uuid4

import pytest

from app.db.recipe_repository import RecipeRepository
from app.models.recipe import RecipeCreate


@pytest.fixture
async def sample_recipe_id(test_session):
    """Create a sample recipe in the DB and return its ID."""
    repo = RecipeRepository(test_session)
    data = RecipeCreate(
        title="Test Recipe",
        description="A delicious test recipe",
        prep_time_minutes=10,
        cook_time_minutes=20,
        servings=4,
        ingredients=["1 cup flour", "2 eggs", "1 cup milk"],
        instructions=["Mix ingredients", "Bake at 350F for 20 minutes"],
        source_url="https://example.com/recipe",
    )
    created = await repo.create(data)
    await test_session.flush()
    return created.id


class TestListRecipes:
    @pytest.mark.asyncio
    async def test_list_empty(self, async_client):
        response = await async_client.get("/api/v1/recipes/")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["has_more"] is False

    @pytest.mark.asyncio
    async def test_list_with_recipes(self, async_client, sample_recipe_id):  # noqa: ARG002
        response = await async_client.get("/api/v1/recipes/")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "Test Recipe"

    @pytest.mark.asyncio
    async def test_list_pagination(self, async_client, test_session):
        repo = RecipeRepository(test_session)
        for i in range(5):
            await repo.create(
                RecipeCreate(
                    title=f"Recipe {i}",
                    ingredients=["item"],
                    instructions=["step"],
                )
            )
        await test_session.flush()

        response = await async_client.get("/api/v1/recipes/?page=1&page_size=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5
        assert data["has_more"] is True

        response = await async_client.get("/api/v1/recipes/?page=3&page_size=2")
        data = response.json()
        assert len(data["items"]) == 1
        assert data["has_more"] is False


class TestGetRecipe:
    @pytest.mark.asyncio
    async def test_get_existing(self, async_client, sample_recipe_id):
        response = await async_client.get(f"/api/v1/recipes/{sample_recipe_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == str(sample_recipe_id)
        assert data["data"]["title"] == "Test Recipe"
        assert data["data"]["ingredients"] == ["1 cup flour", "2 eggs", "1 cup milk"]

    @pytest.mark.asyncio
    async def test_get_not_found(self, async_client):
        response = await async_client.get(f"/api/v1/recipes/{uuid4()}")
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False
        assert "not found" in data["error"].lower()

    @pytest.mark.asyncio
    async def test_get_invalid_uuid(self, async_client):
        response = await async_client.get("/api/v1/recipes/not-a-uuid")
        assert response.status_code == 422


class TestUpdateRecipe:
    @pytest.mark.asyncio
    async def test_update_title(self, async_client, sample_recipe_id):
        response = await async_client.patch(
            f"/api/v1/recipes/{sample_recipe_id}",
            json={"title": "Updated Recipe Title"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["title"] == "Updated Recipe Title"

    @pytest.mark.asyncio
    async def test_update_multiple_fields(self, async_client, sample_recipe_id):
        response = await async_client.patch(
            f"/api/v1/recipes/{sample_recipe_id}",
            json={
                "title": "New Title",
                "description": "New description",
                "servings": 8,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["title"] == "New Title"
        assert data["data"]["description"] == "New description"
        assert data["data"]["servings"] == 8
        assert data["data"]["prep_time_minutes"] == 10

    @pytest.mark.asyncio
    async def test_update_ingredients(self, async_client, sample_recipe_id):
        new_ingredients = ["2 cups sugar", "3 eggs"]
        response = await async_client.patch(
            f"/api/v1/recipes/{sample_recipe_id}",
            json={"ingredients": new_ingredients},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["ingredients"] == new_ingredients

    @pytest.mark.asyncio
    async def test_update_not_found(self, async_client):
        response = await async_client.patch(
            f"/api/v1/recipes/{uuid4()}",
            json={"title": "Updated"},
        )
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False


class TestDeleteRecipe:
    @pytest.mark.asyncio
    async def test_delete_existing(self, async_client, sample_recipe_id):
        response = await async_client.delete(f"/api/v1/recipes/{sample_recipe_id}")
        assert response.status_code == 204

        get_response = await async_client.get(f"/api/v1/recipes/{sample_recipe_id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_not_found(self, async_client):
        response = await async_client.delete(f"/api/v1/recipes/{uuid4()}")
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False

    @pytest.mark.asyncio
    async def test_delete_invalid_uuid(self, async_client):
        response = await async_client.delete("/api/v1/recipes/invalid")
        assert response.status_code == 422


class TestRecipeValidation:
    @pytest.mark.asyncio
    async def test_update_empty_body(self, async_client, sample_recipe_id):
        response = await async_client.patch(
            f"/api/v1/recipes/{sample_recipe_id}",
            json={},
        )
        assert response.status_code == 200

        get_response = await async_client.get(f"/api/v1/recipes/{sample_recipe_id}")
        data = get_response.json()["data"]
        assert data["title"] == "Test Recipe"
        assert data["description"] == "A delicious test recipe"
        assert data["servings"] == 4

    @pytest.mark.asyncio
    async def test_update_invalid_field_type(self, async_client, sample_recipe_id):
        response = await async_client.patch(
            f"/api/v1/recipes/{sample_recipe_id}",
            json={"servings": "not-a-number"},
        )
        assert response.status_code == 422


class TestRecipeResponseFormat:
    @pytest.mark.asyncio
    async def test_response_includes_all_fields(self, async_client, sample_recipe_id):
        response = await async_client.get(f"/api/v1/recipes/{sample_recipe_id}")
        data = response.json()["data"]

        assert "id" in data
        assert "title" in data
        assert "description" in data
        assert "prep_time_minutes" in data
        assert "cook_time_minutes" in data
        assert "servings" in data
        assert "ingredients" in data
        assert "instructions" in data
        assert "source_url" in data
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_created_at_is_set(self, async_client, sample_recipe_id):
        response = await async_client.get(f"/api/v1/recipes/{sample_recipe_id}")
        data = response.json()["data"]
        assert data["created_at"] is not None
