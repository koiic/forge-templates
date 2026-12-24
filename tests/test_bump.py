from datetime import UTC, datetime, timedelta

import bump
import pytest

NOW = datetime(2026, 1, 31, tzinfo=UTC)
OLD = NOW - timedelta(days=30)


def test_newest_skips_fresh_prerelease_and_odd_versions() -> None:
    releases = [
        ("1.9.0", OLD),
        ("1.10.0", OLD),
        ("2.0.0", NOW - timedelta(days=1)),
        ("2.0.0rc1", OLD),
        ("nightly", OLD),
    ]
    assert bump.newest(releases, NOW) == "1.10.0"
    assert bump.newest([], NOW) is None


def test_dependencies_only_move_up(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bump, "pypi_releases", lambda _name: [("1.5.0", OLD)])
    text = '"a>=1.4.0", "b[x]>=1.0", "c>=2.0.0", "uv_build>=1.4.0,<1.5"'
    text = bump.bump_uv_build(bump.bump_dependencies(text))
    assert text == '"a>=1.5.0", "b[x]>=1.5.0", "c>=2.0.0", "uv_build>=1.5.0,<1.6"'


def test_web_packages_only_move_up(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bump, "npm_releases", lambda _name: [("1.5.0", OLD)])
    text = '"@a/b": "^1.4.0", "c": "^2.0.0", "node": ">=1.0"'
    assert bump.bump_npm(text) == '"@a/b": "^1.5.0", "c": "^2.0.0", "node": ">=1.0"'


def test_images_keep_their_style(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bump, "action_releases", lambda _repository: [("v1.5.0+k3s2", OLD)])
    assert bump.bump_images("rancher/k3s:v1.4.0-k3s1 x") == "rancher/k3s:v1.5.0-k3s2 x"
    monkeypatch.setattr(bump, "action_releases", lambda _repository: [("v1.5.0", OLD)])
    assert bump.bump_images("alpine/helm:1.4.0 upgrade") == "alpine/helm:1.5.0 upgrade"
    assert bump.bump_images("alpine/helm:2.0.0") == "alpine/helm:2.0.0"


def test_actions_stay_pinned_to_a_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bump, "action_releases", lambda _repository: [("v2.0.0", OLD)])
    monkeypatch.setattr(bump, "fetch", lambda _url: {"sha": "b" * 40})
    line = f"- uses: o/r@{'a' * 40} # v1.0.0"
    assert bump.bump_actions(line) == f"- uses: o/r@{'b' * 40} # v2.0.0"
