import json
import sys
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ReleaseMetadataTests(unittest.TestCase):
    def test_python_package_declares_v1_1_runtime_and_both_commands(self):
        with (ROOT / "pyproject.toml").open("rb") as handle:
            project = tomllib.load(handle)["project"]
        self.assertEqual(project["version"], "1.1.0")
        self.assertIn("openai>=2.43,<3", project["dependencies"])
        self.assertIn("Pillow>=10", project["dependencies"])
        self.assertEqual(project["scripts"]["pet-image"], "pet_image_cli.cli:main")
        self.assertEqual(
            project["scripts"]["pet-image-pack"], "pet_image_cli.pack:main"
        )

    def test_npm_scripts_are_unique_and_have_distinct_purposes(self):
        raw = (ROOT / "package.json").read_text(encoding="utf-8")
        package = json.loads(raw)
        self.assertEqual(package["version"], "1.1.0")
        self.assertEqual(raw.count('"pack:dry-run"'), 1)
        self.assertIn("scripts/pack.py --dry-run", package["scripts"]["pack:dry-run"])
        self.assertEqual(package["scripts"]["package:dry-run"], "npm pack --dry-run")

    def test_ci_installs_and_exercises_release_shapes(self):
        workflow = (ROOT / ".github/workflows/validate-prompts.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("python -m pip install -e .", workflow)
        self.assertIn("scripts/pack.py --dry-run", workflow)
        self.assertIn("python -m pip wheel . --no-deps", workflow)
        self.assertIn("python -S", workflow)
        self.assertIn("npm run package:dry-run", workflow)


if __name__ == "__main__":
    unittest.main()
