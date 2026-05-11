# souffle-api

A fun little side project that solves one of my bigger gripes with recipe websites... Too many ads, and your scroll position has got to be the most violated thing ever. 
Souffle is a self-hostable recipe planning webpage. You can customize your workflows & even have an agent do exploratory recipe planning, shopping, and searching. Its basically what I want in a recipe website.

## Prerequisites

- **Python 3.14+**
- **[uv](https://docs.astral.sh/uv/)** — Python package manager
- **[Bun](https://bun.sh/)** — repo task entrypoint and web package manager
- **[Podman](https://podman.io/)** — for the PostgreSQL database

## Quick Start

```bash
# 1. Install repo dependencies
bun install

# 2. Install Python dependencies
bun run sync

# 3. Start Postgres, API, and web dev servers
bun run dev
# → API available at http://127.0.0.1:8000
# → Interactive docs at http://127.0.0.1:8000/docs
```

## Commands

Run common commands from the repo root through Bun/Turbo:

| Command | Description |
|---|---|
| `bun run sync` | Install API Python dependencies (`uv sync`) |
| `bun run dev` | Start Postgres, API, and web dev servers |
| `bun run dev:api` | Start only the FastAPI dev server |
| `bun run db:up` | Start Postgres container |
| `bun run db:down` | Stop Postgres container |
| `bun run migrate` | Run Alembic migrations (`upgrade head`) |
| `bun run migration "description"` | Generate a new migration via autogenerate |
| `bun run openapi` | Export `apps/api/openapi.json` |
| `bun run lint` | Lint all projects |
| `bun run format` | Format all projects |
| `bun run test` | Run all tests (API tests require Postgres) |
| `bun run check` | Full repo CI gate |

## Architecture

```
compose.yml                   # Podman Compose Postgres 16 service
package.json                  # API package scripts for Turbo
alembic.ini                   # Alembic config
alembic/                      # Migrations (env.py, versions/)
app/
├── agents/                   # Pydantic-AI agents
│   ├── base.py               #   AgentContext, create_agent factory
│   ├── tools/                #   Reusable agent tools (web.py)
│   └── recipe_agent.py       #   Recipe scraping agent
├── api/
│   ├── deps.py               #   Dependency injection (httpx, settings, session, repos)
│   ├── router.py              #   Main router aggregator
│   └── routes/                #   Route modules
│       ├── health.py          #     Health check
│       └── recipes.py         #     Recipe CRUD + import
├── core/
│   ├── settings.py            #   pydantic-settings config
│   ├── logging.py             #   Structured logging
│   └── exceptions.py          #   SouffleAPIError hierarchy
├── middleware/                 #   ExceptionHandler, RequestLogger
├── models/
│   ├── base.py                #   BaseSchema, TimestampMixin (Pydantic)
│   ├── recipe.py              #   Recipe schemas (Base, Create, Update, Response)
│   └── responses.py           #   APIResponse[T], ErrorResponse, PaginatedResponse[T]
└── db/
    ├── base.py                #   AsyncEngine, session factory, DeclarativeBase
    ├── models.py              #   SQLAlchemy ORM models (RecipeModel)
    ├── repository.py          #   Generic SQLAlchemyRepository[ModelT, CreateT, UpdateT]
    └── recipe_repository.py   #   RecipeRepository (thin subclass)
main.py                        # App factory with lifespan (engine init/dispose)
tests/                         # pytest + pytest-asyncio (real Postgres)
```

### Key Design Decisions

- **Separate ORM models from Pydantic schemas** — SQLAlchemy owns the table; Pydantic owns serialization. `from_attributes=True` bridges them.
- **Generic repository pattern** — `SQLAlchemyRepository` provides CRUD; subclasses add entity-specific queries (e.g., `get_all` with ordering).
- **Session-per-request** — repos receive an `AsyncSession` via `Depends()`, each request gets its own transaction boundary.
- **AI agents for scraping** — recipe import sends a URL to a pydantic-ai agent that fetches and structures recipe data.

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1/recipes` | List recipes (paginated) |
| `GET` | `/api/v1/recipes/{id}` | Get recipe by ID |
| `POST` | `/api/v1/recipes/import` | Import recipe from URL via AI agent |
| `PUT` | `/api/v1/recipes/{id}` | Update a recipe |
| `DELETE` | `/api/v1/recipes/{id}` | Delete a recipe |

## Development

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://souffle:souffle_dev@localhost:5432/souffle` | Postgres connection string |
| `DATABASE_TEST_URL` | `postgresql+asyncpg://souffle:souffle_dev@localhost:5432/souffle_test` | Test database connection |
| `DATABASE_ECHO` | `false` | Log SQL queries |
| `OPENAI_API_KEY` | — | Required for AI agent recipe scraping |

### Testing

Tests run against a real Postgres instance (same Podman container, separate `souffle_test` database):

```bash
bun run db:up    # Ensure Postgres is running
bun run test     # Run the test suite
bun run check    # Full CI gate: lint + format + tests
```

### Code Style

- Python 3.14+, modern type hints (`str | None`, not `Optional[str]`)
- Async-first (`httpx.AsyncClient`, `async def` endpoints)
- Ruff for linting and formatting
- No comments unless complex logic requires explanation

## For AI Agents

See [`AGENTS.md`](AGENTS.md) for detailed conventions, code patterns, and workflow instructions used by AI coding assistants working on this project.
