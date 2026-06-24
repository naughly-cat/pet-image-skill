#!/usr/bin/env python3
"""Skill launcher for the installable pet-image emoji-pack CLI."""

from __future__ import annotations

import shutil
# Delegation uses a discovered executable and an argv list, never a shell.
import subprocess  # nosec B404
import sys
from pathlib import Path
from typing import Callable


REPO_URL = "git+https://github.com/naughly-cat/pet-image-skill"


def find_local_src(script_path: Path) -> Path | None:
    """Locate a repository-local ``src/pet_image_cli/pack.py`` backend."""
    for parent in script_path.parents:
        candidate = parent / "src" / "pet_image_cli" / "pack.py"
        if candidate.is_file():
            return parent / "src"
    return None


def build_delegate_command(
    base: list[str], user_args: list[str], *, separator: bool
) -> list[str]:
    """Build a direct or uv-style delegated command safely."""
    boundary = ["--"] if separator else []
    return [*base, *boundary, *user_args]


def import_pack_main() -> Callable[[list[str] | None], int] | None:
    local_src = find_local_src(Path(__file__).resolve())
    if local_src is not None:
        sys.path.insert(0, str(local_src))
    try:
        from pet_image_cli.pack import main
    except ModuleNotFoundError:
        return None
    return main


def delegate(
    command: list[str], user_args: list[str], *, separator: bool
) -> int:
    completed = subprocess.run(  # nosec B603
        build_delegate_command(command, user_args, separator=separator),
        check=False,
    )
    return completed.returncode


def main(argv: list[str] | None = None) -> int:
    user_args = list(sys.argv[1:] if argv is None else argv)
    pack_main = import_pack_main()
    if pack_main is not None:
        return int(pack_main(user_args) or 0)

    executable = shutil.which("pet-image-pack")
    if executable:
        return delegate([executable], user_args, separator=False)

    uvx = shutil.which("uvx") or shutil.which("uv")
    if uvx:
        if Path(uvx).name == "uv":
            command = [uvx, "tool", "run", "--from", REPO_URL, "pet-image-pack"]
        else:
            command = [uvx, "--from", REPO_URL, "pet-image-pack"]
        return delegate(command, user_args, separator=True)

    print(
        "error: could not find the pet-image-pack backend. Install uv and retry, "
        "or install the CLI first with:\n"
        f"  uv tool install {REPO_URL}\n",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
