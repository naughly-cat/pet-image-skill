#!/usr/bin/env python3
"""Skill launcher for the shared pet-image CLI."""

from __future__ import annotations

import shutil
# Delegation uses a discovered executable and an argv list, never a shell.
import subprocess  # nosec B404
import sys
from pathlib import Path


REPO_URL = "git+https://github.com/naughly-cat/pet-image-skill"


def find_local_src(script_path: Path) -> Path | None:
    """Walk upward from ``script_path`` to locate a bundled ``src/pet_image_cli``.

    Returns the ``src`` directory if found, else ``None``. Unlike a fixed
    ``parents[3]`` index, this resolves correctly for vendored, monorepo, and
    org-namespaced skill layouts, not only the canonical
    ``<repo>/skills/pet-image-skill/scripts/`` depth.
    """
    for parent in script_path.parents:
        candidate = parent / "src" / "pet_image_cli" / "cli.py"
        if candidate.is_file():
            return parent / "src"
    return None


def build_delegate_command(base: list[str], user_args: list[str]) -> list[str]:
    """Launcher command plus forwarded user args, with a ``--`` separator.

    ``uv``/``uvx`` (clap-based) scan the whole arg list for their own flags, so a
    user arg beginning with ``-`` could otherwise be swallowed by the launcher
    instead of reaching ``pet-image``. The ``--`` forces everything after it to be
    forwarded verbatim to the entrypoint.
    """
    return [*base, "--", *user_args]


def import_cli_main():
    script_path = Path(__file__).resolve()

    local_src = find_local_src(script_path)
    if local_src is not None:
        sys.path.insert(0, str(local_src))

    try:
        from pet_image_cli.cli import main  # type: ignore
    except ModuleNotFoundError:
        return None
    return main


def delegate(command: list[str]) -> int:
    completed = subprocess.run(  # nosec B603
        build_delegate_command(command, sys.argv[1:]), check=False
    )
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
