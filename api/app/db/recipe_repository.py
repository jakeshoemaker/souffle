from sqlalchemy import select

from app.db.models import RecipeModel
from app.db.repository import SQLAlchemyRepository
from app.models.recipe import RecipeCreate, RecipeUpdate


class RecipeRepository(SQLAlchemyRepository[RecipeModel, RecipeCreate, RecipeUpdate]):
    model = RecipeModel

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[RecipeModel]:
        stmt = (
            select(RecipeModel)
            .order_by(RecipeModel.created_at.desc(), RecipeModel.id.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
