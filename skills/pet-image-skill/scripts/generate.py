#!/usr/bin/env python3
"""Skill launcher for the shared pet-image CLI."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


REPO_URL = "git+https://github.com/naughly-cat/pet-image-skill"


def import_cli_main():
    script_path = Path(__file__).resolve()

    # Full repo layout: <repo>/skills/pet-image-skill/scripts/generate.py
    if len(script_path.parents) > 3:
        repo_src = script_path.parents[3] / "src"
        if (repo_src / "pet_image_cli" / "cli.py").is_file():
            sys.path.insert(0, str(repo_src))

    try:
        from pet_image_cli.cli import main  # type: ignore
    except ModuleNotFoundError:
        return None
    return main


def delegate(command: list[str]) -> int:
    completed = subprocess.run(command + sys.argv[1:], check=False)
    return completed.returncode


def main() -> int:
    cli_main = import_cli_main()
    if cli_main is not None:
        return int(cli_main(sys.argv[1:]) or 0)

    executable = shutil.which("pet-image")
    if executable:
        return delegate([executable])

    uvx = shutil.which("uvx") or shutil.which("uv")
    if uvx:
        if Path(uvx).name == "uv":
            return delegate([uvx, "tool", "run", "--from", REPO_URL, "pet-image"])
        return delegate([uvx, "--from", REPO_URL, "pet-image"])

    print(
        "error: could not find the pet-image CLI backend. Install uv and retry, "
        "or install the CLI first with:\n"
        f"  uv tool install {REPO_URL}\n",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
