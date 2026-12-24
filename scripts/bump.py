"""Raise the versions pinned in the template to recent releases, and print what changed.

Dependabot cannot read the template's Jinja files, so this does its job for them.
"""

import json
import os
import re
import urllib.request
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from functools import cache
from pathlib import Path
from typing import Any

from packaging.version import InvalidVersion, Version

ROOT = Path(__file__).parents[1]
TEMPLATE = ROOT / "template"
# Compromised releases are usually found within days, so do not take the very newest.
MINIMUM_AGE = timedelta(days=7)


def newest(releases: Iterable[tuple[str, datetime]], now: datetime) -> str | None:
    """The highest stable version that is at least MINIMUM_AGE old."""
    candidates: list[tuple[Version, str]] = []
    for name, published in releases:
        try:
            version = Version(name)
        except InvalidVersion:
            continue
        if not version.is_prerelease and now - published >= MINIMUM_AGE:
            candidates.append((version, name))
    return max(candidates)[1] if candidates else None


def newer(current: str, releases: Iterable[tuple[str, datetime]]) -> str:
    """The version to use: never lower than the current one."""
    found = newest(releases, datetime.now(UTC))
    return found if found and Version(found) > Version(current) else current


def fetch(url: str) -> Any:
    headers = {"User-Agent": "template-version-check"}
    if url.startswith("https://api.github.com/") and (token := os.environ.get("GITHUB_TOKEN")):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as reply:
        return json.load(reply)


@cache
def pypi_releases(package: str) -> list[tuple[str, datetime]]:
    releases = fetch(f"https://pypi.org/pypi/{package}/json")["releases"]
    return [
        (version, min(datetime.fromisoformat(file["upload_time_iso_8601"]) for file in files))
        for version, files in releases.items()
        if files and not all(file["yanked"] for file in files)
    ]


@cache
def npm_releases(package: str) -> list[tuple[str, datetime]]:
    info = fetch(f"https://registry.npmjs.org/{package.replace('/', '%2f')}")
    return [
        (version, datetime.fromisoformat(info["time"][version]))
        for version, details in info["versions"].items()
        if "deprecated" not in details
    ]


@cache
def action_releases(repository: str) -> list[tuple[str, datetime]]:
    releases = fetch(f"https://api.github.com/repos/{repository}/releases?per_page=50")
    return [
        (release["tag_name"], datetime.fromisoformat(release["published_at"]))
        for release in releases
        if not release["draft"] and not release["prerelease"]
    ]


def bump_dependencies(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        name, extras, current = match.groups()
        return f'"{name}{extras or ""}>={newer(current, pypi_releases(name))}"'

    return re.sub(r'"([\w-]+)(\[[\w,]+\])?>=([\d.]+)"', replace, text)


def bump_npm(text: str) -> str:
    return re.sub(
        r'"(@?[\w./-]+)": "\^([\d.]+)"',
        lambda match: f'"{match[1]}": "^{newer(match[2], npm_releases(match[1]))}"',
        text,
    )


def bump_actions(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        repository, _, current = match.groups()
        tag = newer(current, action_releases(repository))
        if tag == current:
            return match[0]
        commit = fetch(f"https://api.github.com/repos/{repository}/commits/{tag}")["sha"]
        return f"uses: {repository}@{commit} # {tag}"

    return re.sub(r"uses: ([\w.-]+/[\w.-]+)@([0-9a-f]{40}) # (\S+)", replace, text)


def bump_uv_image(text: str) -> str:
    return re.sub(
        r"(ghcr\.io/astral-sh/uv:)([\d.]+)",
        lambda match: match[1] + newer(match[2], pypi_releases("uv")),
        text,
    )


# Container image -> the repository whose releases it follows.
IMAGES = {
    "alpine/helm": "helm/helm",
    "aquasec/trivy": "aquasecurity/trivy",
    "ghcr.io/navikt/mock-oauth2-server": "navikt/mock-oauth2-server",
    "ghcr.io/yannh/kubeconform": "yannh/kubeconform",
    "jaegertracing/jaeger": "jaegertracing/jaeger",
    "prom/prometheus": "prometheus/prometheus",
    "rancher/k3s": "k3s-io/k3s",
}


def bump_images(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        image, prefix, current = match.groups()
        # Image tags cannot contain a plus sign, so k3s writes 1.2.3+k3s1 as 1.2.3-k3s1.
        found = newer(current.replace("-", "+"), action_releases(IMAGES[image]))
        return f"{image}:{prefix}{found.removeprefix('v').replace('+', '-')}"

    names = "|".join(map(re.escape, IMAGES))
    return re.sub(rf"({names}):(v?)(\d[\w.-]*)", replace, text)


def bump_uv_build(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        version = Version(newer(match[1], pypi_releases("uv-build")))
        return f'"uv_build>={version},<{version.major}.{version.minor + 1}"'

    return re.sub(r'"uv_build>=([\d.]+),<[\d.]+"', replace, text)


def main() -> None:
    edits = {
        TEMPLATE / "pyproject.toml.jinja": [bump_dependencies, bump_uv_build],
        TEMPLATE / "Dockerfile.jinja": [bump_uv_image],
        **{
            TEMPLATE / name: [bump_images]
            for name in (
                "Makefile.jinja",
                "compose.yaml.jinja",
                "deploy/test-cluster.sh.jinja",
                "tests/test_sso.py.jinja",
            )
        },
        TEMPLATE / "web/package.json.jinja": [bump_npm],
        **{
            path: [bump_actions, bump_images]
            for path in (TEMPLATE / ".github/workflows").glob("*.yml*")
        },
    }
    for path, bumps in edits.items():
        before = after = path.read_text()
        for bump in bumps:
            after = bump(after)
        path.write_text(after)
        for old, new in zip(before.splitlines(), after.splitlines(), strict=True):
            if old != new:
                print(f"- `{old.strip(' ,')}` → `{new.strip(' ,')}`")


if __name__ == "__main__":
    main()
