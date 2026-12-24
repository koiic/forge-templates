# 1. Tooling

**uv** manages Python, dependencies and the lockfile. **Ruff** formats and lints. **ty** checks
types. **pytest** runs the tests. `make` ties them together because it is already installed
nearly everywhere.

- One tool per job, and CI runs the same `make check` you run locally.
- `uv.lock` pins exact versions; Dependabot proposes updates weekly.
- GitHub Actions are pinned to commit hashes, because tags can be moved.

**Revisit if** ty misses errors that matter to you. Pyright and Pyrefly are the alternatives, and
switching only touches `pyproject.toml`, the `Makefile` and `.pre-commit-config.yaml`.
