"""Slow tests: generate each variant for real, then run the checks its own CI would run."""

import subprocess
from pathlib import Path

import pytest
from variants import VARIANTS

pytestmark = pytest.mark.e2e


def run(*command: str, cwd: Path) -> str:
    result = subprocess.run(
        command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False
    )
    assert result.returncode == 0, f"{' '.join(command)}\n{result.stdout}"
    return result.stdout


@pytest.mark.parametrize("variant", VARIANTS)
def test_generated_project_passes_its_own_ci(variant: str, tmp_path: Path) -> None:
    project_type, *options = VARIANTS[variant]
    run("forge", "new", project_type, "my-app", *options, cwd=tmp_path)
    project = tmp_path / "my-app"

    run("uv", "sync", "--locked", cwd=project)
    run("make", "check", cwd=project)
    assert run("git", "status", "--porcelain", cwd=project) == ""

    image = f"forge-e2e-{variant}"
    try:
        run("docker", "build", "--tag", image, ".", cwd=project)
        if project_type == "cli":
            assert run("docker", "run", "--rm", image, "--version", cwd=project).strip() == "0.1.0"
    finally:
        subprocess.run(["docker", "rmi", "--force", image], capture_output=True, check=False)
