# Change or extend the templates

**Change a file.** Edit it under `template/`. If it needs the project name or an option, its name
must end in `.jinja`.

**Add an option.**

1. Add the question to `copier.yml`, with a default and a `when` for the types it applies to.
2. If the option adds whole files, list them under `_exclude`.
3. Add the flag in `src/forge/cli.py`.
4. Add the new combinations to `scripts/variants.py`.

Each option multiplies the combinations to test, so prefer one good default.

**Add a project type.** Do the same, starting with a new choice for `project_type` and a new
`forge new` command.

**Try it.** `forge new` uses the newest tag, so set `FORGE_REF=HEAD` to include unreleased changes:

```bash
FORGE_REF=HEAD forge new api trial --into /tmp
```

**Release.** Run `make check` and `make verify`, commit, then push a tag such as `v0.2.0`. The release
workflow attaches the ready-to-run zips. Only tagged changes reach `forge new` and `forge update`.
