"""Fast tests: render every variant and check the files, without installing anything."""

import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner
from variants import VARIANTS

from forge.cli import app

ROOT = Path(__file__).parents[1]
runner = CliRunner()


def forge_new(args: list[str], into: Path, name: str = "my-app", *extra: str) -> Path:
    command = ["new", args[0], name, *args[1:], "--into", str(into), "--no-git", "--no-install"]
    result = runner.invoke(app, [*command, *extra])
    assert result.exit_code == 0, result.output
    return into / name


def files(project: Path) -> set[str]:
    return {str(path.relative_to(project)) for path in project.rglob("*") if path.is_file()}


@pytest.mark.parametrize("args", VARIANTS.values(), ids=VARIANTS.keys())
def test_renders_cleanly(args: list[str], tmp_path: Path) -> None:
    project = forge_new(args, tmp_path)
    for path in project.rglob("*"):
        assert path.suffix != ".jinja"
        # GitHub workflows and dbt models have their own {{ }} placeholders.
        if path.is_file() and not {".github", "transform", "chart"} & set(path.parts):
            assert not re.search(r"\{%|\{\{|package_name|project_name: \{", path.read_text()), path
        if path.suffix == ".py":
            compile(path.read_text(), path, "exec")
        if path.suffix in {".yml", ".yaml"} and "chart" not in path.parts:
            list(yaml.safe_load_all(path.read_text()))
    assert tomllib.loads((project / "pyproject.toml").read_text())["project"]["name"] == "my-app"


@pytest.mark.parametrize("name", ["a", "long-" * 7 + "name"])
@pytest.mark.parametrize("args", VARIANTS.values(), ids=VARIANTS.keys())
def test_style_does_not_depend_on_the_name(args: list[str], name: str, tmp_path: Path) -> None:
    """Line lengths and import order can change with the name, and would fail the project's CI."""
    project = forge_new(args, tmp_path, name)
    for command in (["format", "--check"], ["check"]):
        result = subprocess.run(
            ["ruff", *command, "--no-cache"], cwd=project, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stdout


def test_each_type_gets_only_its_own_files(tmp_path: Path) -> None:
    cli = files(forge_new(["cli"], tmp_path / "a"))
    api = files(forge_new(["api"], tmp_path / "b"))
    open_api = files(forge_new(["api", "--auth", "none"], tmp_path / "c"))

    assert "src/my_app/cli.py" in cli - api
    assert {"alembic.ini", "compose.yaml", "src/my_app/notes/router.py"} <= api - cli
    assert ".github/workflows/publish.yml" not in cli | api
    assert api - open_api == {
        "tests/test_auth.py",
        *(
            f"src/my_app/auth/{name}.py"
            for name in ("__init__", "dependencies", "models", "router", "schemas", "service")
        ),
    }


def test_rag_replaces_the_notes_example(tmp_path: Path) -> None:
    rag = files(forge_new(["rag"], tmp_path / "a"))
    api = files(forge_new(["api"], tmp_path / "b"))
    assert {"evals/cases.yaml", "src/my_app/assistant/agent.py"} <= rag - api
    assert not any("notes" in path for path in rag)
    assert not any("evals" in path or "documents" in path for path in api)


def test_fullstack_adds_a_web_app(tmp_path: Path) -> None:
    web = files(forge_new(["fullstack"], tmp_path / "a"))
    no_auth = files(forge_new(["fullstack", "--auth", "none"], tmp_path / "b"))
    api = files(forge_new(["api"], tmp_path / "c"))
    assert {"web/src/auth/AuthPage.tsx", "web/src/App.tsx", "src/my_app/web.py"} <= web - api
    assert api <= web
    assert not any("auth" in path for path in no_auth)


def test_data_has_no_api(tmp_path: Path) -> None:
    data = files(forge_new(["data"], tmp_path / "a"))
    cli = files(forge_new(["cli"], tmp_path / "b"))
    assert {"transform/dbt_project.yml", ".dagster/dagster.yaml", "compose.yaml"} <= data - cli
    assert not any("notes" in path or "migrations" in path or "cli" in path for path in data)


def test_devops_adds_deployment_to_the_api(tmp_path: Path) -> None:
    devops = files(forge_new(["devops"], tmp_path / "a"))
    api = files(forge_new(["api"], tmp_path / "b"))
    assert api < devops
    assert {"infra/cluster.tf", "deploy/chart/Chart.yaml", "docs/runbook.md"} <= devops
    assert (tmp_path / "a/my-app/deploy/test-cluster.sh").stat().st_mode & 0o100


def test_fde_combines_rag_and_fullstack(tmp_path: Path) -> None:
    fde = files(forge_new(["fde"], tmp_path / "a"))
    assert {"evals/cases.yaml", "web/src/auth/AuthPage.tsx", "docs/customer/security.md"} <= fde
    assert not {path for path in fde if "notes" in path}
    rag = files(forge_new(["rag"], tmp_path / "b"))
    assert rag < fde


def test_awkward_description(tmp_path: Path) -> None:
    description = r"""It's "quoted" \ café 🎉"""
    project = forge_new(["cli"], tmp_path, "my-app", "--description", description)
    metadata = tomllib.loads((project / "pyproject.toml").read_text())
    assert metadata["project"]["description"] == description
    for path in project.rglob("*.py"):
        compile(path.read_text(), path, "exec")


@pytest.mark.parametrize("name", ["My-App", "1app", "a--b", "../evil", "a_b"])
def test_bad_names_are_rejected(name: str, tmp_path: Path) -> None:
    result = runner.invoke(app, ["new", "cli", name, "--into", str(tmp_path / "in"), "--no-git"])
    assert result.exit_code == 1
    assert "lowercase" in result.output
    assert files(tmp_path) == set()


@pytest.mark.parametrize("name", ["class", "json", "tests"])
def test_names_that_break_imports_are_rejected(name: str, tmp_path: Path) -> None:
    result = runner.invoke(app, ["new", "cli", name, "--into", str(tmp_path), "--no-git"])
    assert result.exit_code == 1
    assert "clash" in result.output


def test_existing_folder_is_left_alone(tmp_path: Path) -> None:
    (tmp_path / "my-app").mkdir()
    result = runner.invoke(app, ["new", "cli", "my-app", "--into", str(tmp_path)])
    assert result.exit_code == 1
    assert "already exists" in result.output


def test_update_refuses_other_projects(tmp_path: Path) -> None:
    result = runner.invoke(app, ["update", str(tmp_path)])
    assert result.exit_code == 1
    assert "not created by forge" in result.output


def test_update_merges_template_changes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A newer template version arrives without losing the user's edits."""

    def git(*args: str, cwd: Path) -> None:
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(["git", *identity, *args], cwd=cwd, check=True, capture_output=True)

    def commit(repo: Path) -> None:
        git("add", "--all", cwd=repo)
        git("commit", "--message", "change", cwd=repo)

    template = tmp_path / "template-repo"
    shutil.copytree(ROOT / "template", template / "template")
    shutil.copy(ROOT / "copier.yml", template)
    git("init", cwd=template)
    commit(template)
    git("tag", "v0.1.0", cwd=template)
    monkeypatch.setenv("FORGE_TEMPLATE", str(template))
    monkeypatch.delenv("FORGE_REF")

    project = forge_new(["api", "--db", "sqlite"], tmp_path)
    git("init", cwd=project)
    readme = project / "README.md"
    readme.write_text(readme.read_text() + "\nMy own notes.\n")
    commit(project)

    with (template / "template" / ".gitignore.jinja").open("a") as gitignore:
        gitignore.write("new-in-v2/\n")
    commit(template)
    git("tag", "v0.2.0", cwd=template)

    result = runner.invoke(app, ["update", str(project)])
    assert result.exit_code == 0, result.output
    assert "new-in-v2/" in (project / ".gitignore").read_text()
    assert "My own notes." in readme.read_text()
    answers = yaml.safe_load((project / ".copier-answers.yml").read_text())
    assert (answers["_commit"], answers["db"]) == ("v0.2.0", "sqlite")
