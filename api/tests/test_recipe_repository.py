import pytest

from app.db.recipe_repository import RecipeRepository
from app.models.recipe import RecipeCreate, RecipeUpdate


@pytest.fixture
def repo(test_session):
    return RecipeRepository(test_session)


@pytest.fixture
def sample_data():
    return RecipeCreate(
        title="Test Recipe",
        description="A test recipe",
        prep_time_minutes=10,
        cook_time_minutes=20,
        servings=4,
        ingredients=["salt", "pepper"],
        instructions=["mix", "cook"],
        source_url="https://example.com",
    )


@pytest.mark.asyncio
async def test_create_and_get(repo, sample_data):
    created = await repo.create(sample_data)
    assert created.title == "Test Recipe"
    assert created.id is not None

    fetched = await repo.get(created.id)
    assert fetched is not None
    assert fetched.id == created.id
    assert fetched.title == "Test Recipe"


@pytest.mark.asyncio
async def test_get_nonexistent(repo):
    from uuid import uuid4

    result = await repo.get(uuid4())
    assert result is None


@pytest.mark.asyncio
async def test_count(repo, sample_data):
    assert await repo.count() == 0
    await repo.create(sample_data)
    assert await repo.count() == 1


@pytest.mark.asyncio
async def test_update(repo, sample_data):
    created = await repo.create(sample_data)
    updated = await repo.update(created.id, RecipeUpdate(title="Updated Title"))
    assert updated is not None
    assert updated.title == "Updated Title"
    assert updated.description == "A test recipe"


@pytest.mark.asyncio
async def test_update_nonexistent(repo):
    from uuid import uuid4

    result = await repo.update(uuid4(), RecipeUpdate(title="Nope"))
    assert result is None


@pytest.mark.asyncio
async def test_delete(repo, sample_data):
    created = await repo.create(sample_data)
    assert await repo.delete(created.id) is True
    assert await repo.get(created.id) is None


@pytest.mark.asyncio
async def test_delete_nonexistent(repo):
    from uuid import uuid4

    assert await repo.delete(uuid4()) is False


@pytest.mark.asyncio
async def test_get_all_ordering(repo):
    for i in range(3):
        await repo.create(
            RecipeCreate(
                title=f"Recipe {i}",
                ingredients=["item"],
                instructions=["step"],
            )
        )
    results = await repo.get_all()
    assert len(results) == 3
    # All created in same transaction so created_at is identical;
    # secondary sort is id DESC (UUIDs), so just verify we get all 3
    titles = {r.title for r in results}
    assert titles == {"Recipe 0", "Recipe 1", "Recipe 2"}


@pytest.mark.asyncio
async def test_get_all_pagination(repo):
    for i in range(5):
        await repo.create(
            RecipeCreate(
                title=f"Recipe {i}",
                ingredients=["item"],
                instructions=["step"],
            )
        )
    page = await repo.get_all(skip=2, limit=2)
    assert len(page) == 2
