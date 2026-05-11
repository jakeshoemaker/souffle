# souffle-api

FastAPI backend for recipe scraping and meal planning using pydantic-ai agents.

## Commands

Run common commands from the repo root:

```bash
uv run fastapi dev             # dev server
uv sync --group dev            # Install dependencies + dev
uv run ruff check .            # lint
uv run ruff check --fix .      # Auto-fix lint issues
uv run ruff format .           # Format code
uv run pytest -q               # Run tests
```

## How to Work

### Think Before You Write

- **Read existing code first.** Before creating or modifying any file, read the surrounding files to understand conventions, imports, and patterns already in use. Never assume — verify.
- **Spec before you build.** For any feature beyond a trivial fix, write a spec in `specs/` first. The spec forces you to define the contract (inputs/outputs), identify where files live, and decompose tasks before touching code. Get alignment before writing implementation.
- **Decompose into small, ordered tasks.** Break work into a sequence where each step produces a working, testable state: Models → Repository → Routes → Tests. Never implement everything at once.

### How to Write Code

- **Follow the existing file, not your instincts.** Every new file should look like it was written by the same person who wrote the existing ones. Match imports, naming, spacing, type hint style, and structure exactly.
- **Separate models by lifecycle role.** Don't use one model for everything. Use distinct schemas: `*Base` (shared fields), `*Create` (input), `*Update` (partial input, all optional), the entity itself (with ID/timestamps), and `*Response` (public contract). This prevents leaking internals and keeps each layer's concerns clean.
- **Depend on interfaces, not implementations.** Routes should depend on repository interfaces via `Depends()`, not import concrete classes directly. This makes swapping implementations (in-memory → database) a one-line change and makes testing trivial.
- **Use FastAPI's `Depends` for everything shared.** Settings, HTTP clients, repositories — inject them all. This is how you get testability without mocking imports.

### How to Validate

- **Check as you go, not at the end.** Run lint + format + tests after each logical chunk of work, not just when you think you're done. Catching issues early prevents cascading mistakes.
- **Test the unhappy paths.** Every route needs tests for 404, 422 (bad input), and empty states — not just the happy path. If a route can fail, prove it fails correctly.
- **Isolate test state.** Stateful dependencies (like in-memory repos) must be reset between tests. Use `autouse=True` fixtures that reset before and after each test. Cross-test pollution is the hardest bug to find.
- **Run the full suite, not just your new tests.** New code must not break existing functionality. Prefer `bun run check` from the repo root, or for API-only work: `uv run ruff check . && uv run ruff format --check . && uv run pytest`.

### Workflow Summary

**Feature Development:** Spec → Implement → Validate → Evaluate

1. **Spec** – Write spec in `specs/` defining contracts, file locations, task order, and test cases
2. **Implement** – Build in order (models → data layer → routes → tests), validating after each step
3. **Validate** – Run ci-check: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`
4. **Evaluate** – Update this file with any new patterns or conventions discovered

## Architecture

```
compose.yml               # Podman Compose Postgres 16 service
package.json              # API package scripts for Turbo
alembic.ini               # Alembic config
alembic/                  # Migrations (env.py, versions/)
app/
├── agents/               # Pydantic-AI agents
│   ├── base.py           # AgentContext, create_agent factory
│   ├── tools/            # Reusable agent tools (web.py)
│   └── recipe_agent.py
├── api/
│   ├── deps.py           # Dependencies factory (httpx client, settings, session, repos)
│   ├── router.py         # Main router aggregator
│   └── routes/           # Route modules (health.py, recipes.py)
├── core/
│   ├── settings.py       # pydantic-settings config (SecretStr, lru_cache)
│   ├── logging.py        # Structured logging setup
│   └── exceptions.py     # SouffleAPIError hierarchy
├── middleware/            # ExceptionHandler, RequestLogger (X-Request-ID)
├── models/
│   ├── base.py           # BaseSchema, TimestampMixin (Pydantic)
│   ├── recipe.py         # Recipe Pydantic schemas (Base, Create, Update, Response)
│   └── responses.py      # APIResponse[T], ErrorResponse, PaginatedResponse[T]
└── db/
    ├── base.py           # AsyncEngine, async_sessionmaker, DeclarativeBase, TimestampMixin (ORM)
    ├── models.py          # SQLAlchemy ORM models (RecipeModel)
    ├── repository.py      # Generic SQLAlchemyRepository[ModelT, CreateT, UpdateT]
    └── recipe_repository.py  # RecipeRepository (thin subclass)
main.py                   # create_app factory with lifespan (engine init/dispose)
tests/                    # pytest + pytest-asyncio (real Postgres for integration)
```

## Code Patterns

### Settings
```python
from app.core.settings import get_settings
settings = get_settings()  # Cached singleton
```

### Dependencies (in routes)
```python
from fastapi import Depends
from app.api.deps import get_settings_dep, get_http_client

@router.get("/")
async def endpoint(settings: Settings = Depends(get_settings_dep)):
    ...
```

### API Responses
```python
from app.models.responses import APIResponse
return APIResponse(data={"key": "value"})  # {"success": true, "data": {...}}
```

### Database Session (in routes)
```python
from fastapi import Depends
from app.api.deps import get_recipe_repository
from app.db.recipe_repository import RecipeRepository

@router.get("/")
async def endpoint(repo: RecipeRepository = Depends(get_recipe_repository)):
    ...
```

### Custom Exceptions
```python
from app.core.exceptions import NotFoundError, ValidationError
raise NotFoundError("Recipe", recipe_id)  # Auto-handled by middleware → 404
```

### Creating Agents
```python
from app.agents.base import create_agent, AgentContext
from app.agents.tools.web import register_web_tools

agent = create_agent(system_prompt="...", output_type=MyModel)
register_web_tools(agent)  # Add web_fetch tool
```

## Code Style

- Python 3.14+, modern type hints (`str | None`, not `Optional[str]`)
- Use `pydantic.BaseModel` for data models, `dataclass` for agent context
- Async-first: `httpx.AsyncClient` for HTTP, `async def` for endpoints
- Formatting: Ruff handles everything (imports sorted automatically)
- No comments unless complex logic requires explanation
