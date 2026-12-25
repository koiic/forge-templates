# forge

Start projects in Python, with a React frontend if you need one, that are ready for production: tested, typed, containerised and with CI.

From a checkout of this repository:

```bash
make install
```

Then, from any folder:

```bash
forge new api my-app
```

You can also install without a checkout: `uv tool install git+https://github.com/koiic/forge-templates`.

You need [uv](https://docs.astral.sh/uv/) and Git. Every type except `cli` and `data` also needs Docker, and `fullstack` needs
Node.js 24.15 or newer.

## Project types

| Command | You get | Options (default first) |
|---|---|---|
| `forge new cli NAME` | Typer, structured logs | `--no-publish`, `--publish` (PyPI workflow) |
| `forge new api NAME` | FastAPI, SQLAlchemy, Alembic | `--db postgres\|sqlite`, `--auth jwt\|none` |
| `forge new rag NAME` | `api` plus Claude, hybrid search, citations, evals, tracing | `--auth jwt\|none` |
| `forge new fullstack NAME` | `api` plus React, TypeScript, a generated API client, browser tests | `--auth jwt\|none` |
| `forge new devops NAME` | `api` plus Helm, OpenTofu for AWS, metrics, tested alerts, a runbook | |
| `forge new fde NAME` | `rag` plus a web app, single sign-on, connectors, an MCP server, demo mode, customer documents | |
| `forge new data NAME` | dlt, dbt, DuckDB, Dagster, tested sample pipeline | |

All include uv, Ruff, ty, pytest, Docker, GitHub Actions, Dependabot, Git hooks, a `CLAUDE.md` and
decision records. `forge new api --help` lists every option.



## Other ways to start

- **Claude Code:** `make skill` links the `new-project` skill into `~/.claude/skills`. Claude then
  uses forge when you ask for a new project, or when you type `/new-project`.
- **Download:** each GitHub release has a ready-to-run zip per combination, such as
  `api-postgres-jwt.zip`. The project inside is called `my-app`.
- **Without installing:** `uvx copier copy gh:koiic/forge-templates my-app` asks the questions
  interactively. Run `make setup` in the result.

## Keep projects up to date

```bash
forge update path/to/project
```

This merges template improvements into a project and keeps your edits. It needs the template to have
a Git version tag that is newer than the one the project was created from.

## Cookbook

- [Add a feature to an API](cookbook/add-an-api-feature.md)
- [Add a page to a full-stack app](cookbook/add-a-page.md)
- [Add a source to a data pipeline](cookbook/add-a-data-source.md)
- [Start a customer project](cookbook/start-a-customer-project.md)
- [Add a metric and an alert](cookbook/add-an-alert.md)
- [Improve a RAG app](cookbook/improve-a-rag-app.md)
- [Add a command to a CLI](cookbook/add-a-cli-command.md)
- [Change or extend the templates](cookbook/extend-the-templates.md)

## How the templates stay current

- **Every day**, a workflow generates every variant with the newest dependencies and runs its checks.
  If one breaks, it opens an issue. It also raises pinned versions and opens a pull request, but only
  after everything passes. Releases must be 7 days old, so a bad one has time to be caught.
- **When you ask**, the `review-tools` skill compares the choices in [docs/radar.md](docs/radar.md)
  with their alternatives. It proposes changes with evidence, and you decide.

The pull request step needs one repository setting: Settings > Actions > General > "Allow GitHub
Actions to create and approve pull requests".

## How it works

| Path | Purpose |
|---|---|
| `copier.yml` | The questions, and which files belong to which project type |
| `template/` | The files. Only names ending in `.jinja` are filled in |
| `src/forge/` | The `forge` command, a thin layer over [Copier](https://copier.readthedocs.io) |
| `skills/new-project/` | The Claude Code skill |
| `scripts/bump.py` | Raises pinned versions |
| `scripts/variants.py` | Every supported combination of options |

`make check` renders every variant in seconds. `make verify` generates each one for real, runs its
own CI checks and builds its Docker image.

## License

[MIT](LICENSE)
