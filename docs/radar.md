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
| Web framework | React, Vite | Next.js, Svelte, HTMX | Most projects need server rendering |
| Web language | TypeScript 7 | | |
| API client | openapi-typescript, openapi-fetch | Hey API, Orval | It still needs its own TypeScript 5 when an alternative does not |
| Server data in the web app | TanStack Query | SWR | It is no longer maintained |
| Web lint and format | Biome | Oxlint with Prettier, ESLint | We need a rule that only ESLint has |
| Styles | Tailwind CSS | CSS Modules | It blocks a content security policy or slows builds |
| Web packages | npm | pnpm, Bun | Installs become slow, or a project has many web packages |
| Web tests | Vitest, Playwright | | |
| Data loading | dlt | Airbyte, Fivetran, plain Python | A managed service costs less than maintaining connectors |
| Data transformation | dbt Core 1.12 | dbt 2, SQLMesh | dbt 2 can read DuckDB 2 files: tried in December 2026, it could not |
| Warehouse | DuckDB | Postgres, Snowflake, BigQuery | Several writers, or more data than one machine handles |
| Pipeline runs | Dagster | Airflow, Prefect | A team already runs another one |
| Deployment | Kubernetes, Helm | Kustomize, Cloud Run, ECS | A project is one service without a cluster: use a container service |
| Infrastructure code | OpenTofu | Terraform, Pulumi | A provider or feature we need only supports Terraform |
| Metrics and alerts | Prometheus | OpenTelemetry metrics, Datadog | One pipeline for traces and metrics is simpler |
| Security scan | Trivy | Grype, Checkov | It misses problems that another scanner finds |
| Test cluster | k3s in Docker | kind, k3d | It no longer runs without installing anything |
| Single sign-on | Authlib, OpenID Connect | WorkOS, Auth0, Keycloak | Customers need SAML or automatic removal of users |
| Assistant access | MCP Python SDK | FastMCP | We need OAuth or features that the SDK lacks |
| Connectors | Own code, httpx2 | dlt, Airbyte | A customer has more than a few sources |
| Git hooks | prek | pre-commit | It breaks on a hook that pre-commit runs |
| Templates | Copier | Cookiecutter with Cruft | `copier update` stops being reliable |

## Changes

- 2026-12-24: added the customer project tools.
- 2026-12-24: added the deployment tools.
- 2026-12-24: added the data tools. dbt 2 is the default for new installs, but its DuckDB driver cannot
  open DuckDB 2 files, and it downloads drivers when it runs. Staying on 1.12, which is supported.
- 2026-12-24: added the web tools. Neither openapi-typescript nor Hey API runs on TypeScript 7 yet.
- 2026-12-24: added the RAG tools.
- 2026-12-24: first version.
