# Tool radar

What the templates use, what could replace it, and what would justify the change. The `review-tools`
skill keeps this current.

Last reviewed: 2026-12-24

| Job | Choice | Alternatives | Switch if |
|---|---|---|---|
| Packages and Python | uv | Poetry, PDM | uv stops being maintained in the open |
| Lint and format | Ruff | Black with Flake8 | A rule we rely on is missing |
| Types | ty | Pyright, Pyrefly | ty misses real errors that another checker catches |
| CLI | Typer | Click, Cyclopts | Typer blocks a feature we need |
| API | FastAPI | Litestar, Django | We need an admin site or a full framework |
| Database access | SQLAlchemy, Alembic | SQLModel, plain psycopg | Async support or typing falls behind |
| Database | Postgres, SQLite | | A project has a specific need, handled in that project |
| Password hashing | pwdlib (Argon2) | argon2-cffi | It is no longer maintained |
| Tokens | PyJWT | joserfc | We need encrypted tokens or key sets |
| Logging | structlog | Loguru, OpenTelemetry logs | Tracing arrives and one library can do both |
| Agent framework | Pydantic AI | Anthropic SDK, LangGraph | We need long-running workflows that survive restarts |
| Model | Claude Opus 5.6 | Claude Sonnet 5.6 | `make eval-answers` holds up on a cheaper model |
| Vector search | pgvector | Qdrant, Turbopuffer | Millions of passages make Postgres slow |
| Embeddings | bge-small through fastembed | Voyage, larger open models | `make eval` improves enough to justify a service |
| Evals | Pydantic Evals | Inspect, Braintrust | We need shared dashboards or human review |
| Tracing | OpenTelemetry | Logfire, Langfuse | Never for the standard; the viewer is a free choice |
| Git hooks | prek | pre-commit | It breaks on a hook that pre-commit runs |
| Templates | Copier | Cookiecutter with Cruft | `copier update` stops being reliable |

## Changes

- 2026-12-24: added the RAG tools.
- 2026-12-24: first version.
