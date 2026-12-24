import pytest


@pytest.fixture(autouse=True)
def use_working_tree(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test the template as it is now, not as it was at the newest tag."""
    monkeypatch.setenv("FORGE_REF", "HEAD")
