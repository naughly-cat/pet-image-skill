import importlib.util
import sys
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER_PATH = ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"

spec = importlib.util.spec_from_file_location("pet_image_pack_launcher", LAUNCHER_PATH)
assert spec and spec.loader
launcher = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = launcher
spec.loader.exec_module(launcher)


class PackLauncherTests(unittest.TestCase):
    def test_uv_delegate_inserts_argument_boundary(self):
        self.assertEqual(
            launcher.build_delegate_command(
                ["uvx", "--from", "repo", "pet-image-pack"],
                ["--size", "square"],
                separator=True,
            ),
            [
                "uvx", "--from", "repo", "pet-image-pack", "--",
                "--size", "square",
            ],
        )

    def test_direct_delegate_does_not_insert_argument_boundary(self):
        self.assertEqual(
            launcher.build_delegate_command(
                ["pet-image-pack"], ["--size", "square"], separator=False
            ),
            ["pet-image-pack", "--size", "square"],
        )

    def test_find_local_src_locates_pack_core(self):
        local_src = launcher.find_local_src(LAUNCHER_PATH.resolve())
        self.assertEqual(local_src, ROOT / "src")

    def test_python_project_exposes_pack_console_script(self):
        with (ROOT / "pyproject.toml").open("rb") as handle:
            project = tomllib.load(handle)
        self.assertEqual(
            project["project"]["scripts"]["pet-image-pack"],
            "pet_image_cli.pack:main",
        )


if __name__ == "__main__":
    unittest.main()
