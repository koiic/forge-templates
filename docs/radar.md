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
| Git hooks | prek | pre-commit | It breaks on a hook that pre-commit runs |
| Templates | Copier | Cookiecutter with Cruft | `copier update` stops being reliable |

## Changes

- 2026-12-24: first version.
