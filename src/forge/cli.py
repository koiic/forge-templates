"""The forge command: a thin layer over Copier with one subcommand per project type."""

import json
import keyword
import os
import shutil
import subprocess
import sys
from enum import StrEnum
from importlib.metadata import distribution
from pathlib import Path
from typing import Annotated, Any

import copier
import typer
import yaml
from copier.errors import CopierError

ANSWERS_FILE = ".copier-answers.yml"

app = typer.Typer(no_args_is_help=True, help="Start production-ready Python projects.")
new = typer.Typer(no_args_is_help=True, help="Create a project.")
app.add_typer(new, name="new")


class Database(StrEnum):
    postgres = "postgres"
    sqlite = "sqlite"


class Auth(StrEnum):
    jwt = "jwt"
    none = "none"


Name = Annotated[str, typer.Argument(help="Project name, such as my-app.")]
Description = Annotated[str | None, typer.Option("--description", "-d", help="One-line summary.")]
Into = Annotated[
    Path,
    typer.Option(
        "--into", help="Parent folder. The project becomes a new folder inside it.", file_okay=False
    ),
]
Git = Annotated[bool, typer.Option(help="Create a Git repository with a first commit.")]
Install = Annotated[bool, typer.Option(help="Install dependencies and write uv.lock.")]


def fail(message: str) -> typer.Exit:
    typer.secho(message, fg="red", err=True)
    return typer.Exit(1)


def template_source() -> str:
    """FORGE_TEMPLATE if set, otherwise wherever this command was installed from."""
    if source := os.environ.get("FORGE_TEMPLATE"):
        return source
    checkout = Path(__file__).parents[2]
    if (checkout / "copier.yml").is_file():
        return str(checkout)
    # `uv tool install git+<url>` records the URL it used.
    origin = json.loads(distribution("forge-templates").read_text("direct_url.json") or "{}")
    if "vcs_info" in origin:
        return f"git+{origin['url']}"  # The prefix tells Copier that this is a Git URL.
    raise fail(
        "Template not found. Install forge from a checkout or a Git URL, as the README shows, "
        "or set FORGE_TEMPLATE to a path or Git URL."
    )


def run(*command: str, cwd: Path) -> None:
    typer.secho(f"$ {' '.join(command)}", dim=True, err=True)
    try:
        subprocess.run(command, cwd=cwd, check=True)
    except FileNotFoundError as error:
        raise fail(f"{command[0]} is not installed.") from error
    except subprocess.CalledProcessError as error:
        raise fail(f"`{' '.join(command)}` failed. The project is in {cwd}.") from error


def git_config(key: str) -> str:
    if not shutil.which("git"):
        return ""
    result = subprocess.run(["git", "config", key], capture_output=True, text=True, check=False)
    return result.stdout.strip()


def create(
    project_type: str,
    name: str,
    description: str | None,
    into: Path,
    git: bool,
    install: bool,
    **answers: Any,
) -> None:
    target = into.resolve() / name
    if target.exists():
        raise fail(f"{target} already exists.")

    if keyword.iskeyword(name) or name in {*sys.stdlib_module_names, "tests"}:
        raise fail(f"{name} would clash with a Python name. Choose another.")

    data = {"project_type": project_type, "project_name": name, **answers}
    if description:
        data["description"] = description
    if author := git_config("user.name"):
        data["author_name"] = author
    try:
        copier.run_copy(
            template_source(),
            target,
            data=data,
            defaults=True,
            quiet=True,
            # Copier uses the newest tag by default. HEAD tries out unreleased changes.
            vcs_ref=os.environ.get("FORGE_REF"),
        )
    except (CopierError, ValueError) as error:
        raise fail(str(error)) from error

    if install:
        run("uv", "sync", "--quiet", cwd=target)
        if project_type in {"fullstack", "fde"}:
            run("npm", "--prefix", "web", "install", "--no-audit", "--no-fund", cwd=target)
            run("make", "client", cwd=target)
    if git:
        run("git", "init", "--quiet", "--initial-branch=main", cwd=target)
        run("git", "add", "--all", cwd=target)
        run("git", "commit", "--quiet", "--message", "Start from the forge template", cwd=target)

    typer.secho(f"\nCreated {target}", fg="green")
    typer.echo(
        f"\n  cd {target}\n  make setup\n  make {'check' if project_type == 'cli' else 'dev'}"
    )


@new.command("cli")
def new_cli(
    name: Name,
    description: Description = None,
    publish: Annotated[bool, typer.Option(help="Add a PyPI publishing workflow.")] = False,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """A command-line tool: Typer, structured logs, tests, Docker and CI."""
    create("cli", name, description, into, git, install, publish=publish)


@new.command("api")
def new_api(
    name: Name,
    description: Description = None,
    db: Annotated[Database, typer.Option(help="Database.")] = Database.postgres,
    auth: Annotated[Auth, typer.Option(help="Authentication.")] = Auth.jwt,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """An HTTP API: FastAPI, SQLAlchemy, Alembic, tests, Docker and CI."""
    create("api", name, description, into, git, install, db=db.value, auth=auth.value)


@new.command("rag")
def new_rag(
    name: Name,
    description: Description = None,
    auth: Annotated[Auth, typer.Option(help="Authentication.")] = Auth.jwt,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """An API that answers questions from documents: Claude, pgvector, citations and evals."""
    create("rag", name, description, into, git, install, auth=auth.value)


@new.command("fullstack")
def new_fullstack(
    name: Name,
    description: Description = None,
    auth: Annotated[Auth, typer.Option(help="Authentication.")] = Auth.jwt,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """A web app: React and TypeScript on top of the API, with a generated client."""
    create("fullstack", name, description, into, git, install, auth=auth.value)


@new.command("data")
def new_data(
    name: Name,
    description: Description = None,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """A data pipeline: dlt, dbt and DuckDB, run by Dagster."""
    create("data", name, description, into, git, install)


@new.command("devops")
def new_devops(
    name: Name,
    description: Description = None,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """An API ready for Kubernetes: Helm, OpenTofu for AWS, metrics, alerts and a runbook."""
    create("devops", name, description, into, git, install)


@new.command("fde")
def new_fde(
    name: Name,
    description: Description = None,
    into: Into = Path(),
    git: Git = True,
    install: Install = True,
) -> None:
    """A customer project: document assistant, SSO, connectors, MCP, demo mode and documents."""
    create("fde", name, description, into, git, install)


@app.command()
def update(
    project: Annotated[Path, typer.Argument(help="Project to update.", file_okay=False)] = Path(),
) -> None:
    """Bring template improvements into a project created earlier.

    Your own changes are kept. Conflicts are marked in the files, as in a Git merge.
    """
    answers_file = project / ANSWERS_FILE
    if not answers_file.is_file():
        raise fail(f"{project.resolve()} was not created by forge ({ANSWERS_FILE} is missing).")
    if "_commit" not in yaml.safe_load(answers_file.read_text()):
        raise fail(
            "This project was created before the template had a tagged version, "
            "so there is nothing to compare against."
        )
    try:
        copier.run_update(project, defaults=True, overwrite=True, quiet=True)
    except (CopierError, ValueError) as error:
        raise fail(str(error)) from error
    typer.secho(
        "Updated. Review with `git diff`, then run `make setup` and `make check`.", fg="green"
    )
