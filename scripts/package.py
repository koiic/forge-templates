"""Zip every variant as a ready-to-run project called my-app."""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from variants import VARIANTS


def package(variant: str, output: Path, source: str) -> None:
    project_type, *options = VARIANTS[variant]
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(
            ["forge", "new", project_type, "my-app", *options, "--into", folder, "--no-git"],
            check=True,
            env=os.environ | {"FORGE_REF": "HEAD"},
        )
        project = Path(folder) / "my-app"
        shutil.rmtree(project / ".venv")
        for modules in ("web/node_modules", "web/tools/api-client/node_modules"):
            shutil.rmtree(project / modules, ignore_errors=True)
        # Point `forge update` at the published template instead of this checkout.
        answers = project / ".copier-answers.yml"
        text = answers.read_text()
        text = re.sub(r"^_src_path: .*$", f"_src_path: {source}", text, flags=re.MULTILINE)
        answers.write_text(text)
        shutil.make_archive(str(output / variant), "zip", folder, "my-app")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", required=True, help="Git URL of the published template")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for variant in VARIANTS:
        package(variant, args.output.resolve(), args.source)


if __name__ == "__main__":
    main()
