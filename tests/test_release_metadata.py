import json
import tomllib
import unittest
from pathlib import Path

from pet_image_cli import __version__


ROOT = Path(__file__).resolve().parents[1]


class ReleaseMetadataTests(unittest.TestCase):
    def test_python_package_declares_v1_1_runtime_and_both_commands(self):
        with (ROOT / "pyproject.toml").open("rb") as handle:
            project = tomllib.load(handle)["project"]
        self.assertEqual(project["version"], "1.1.0")
        self.assertEqual(__version__, project["version"])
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
        self.assertEqual(raw.count('"sync:data"'), 1)
        self.assertEqual(raw.count('"sync:data:check"'), 1)
        self.assertIn("--check", package["scripts"]["sync:data:check"])
        self.assertIn("scripts/pack.py --dry-run", package["scripts"]["pack:dry-run"])
        self.assertEqual(package["scripts"]["package:dry-run"], "npm pack --dry-run")

    def test_ci_installs_and_exercises_release_shapes(self):
        workflow = (ROOT / ".github/workflows/validate-prompts.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("python -m pip install -e .", workflow)
        self.assertIn("npm run sync:data:check", workflow)
        self.assertIn("scripts/pack.py --dry-run", workflow)
        self.assertIn("python -m pip wheel . --no-deps", workflow)
        self.assertIn("python -S", workflow)
        self.assertIn("npm run package:dry-run", workflow)
        self.assertIn("pet_image_cli/data/emoji-library.json", workflow)
        self.assertIn("pet_image_cli/data/emoji-templates.json", workflow)

    def test_skill_discovery_covers_emoji_pack_requests(self):
        skill = (ROOT / "skills/pet-image-skill/SKILL.md").read_text(
            encoding="utf-8"
        )
        frontmatter = skill.split("---", 2)[1].lower()
        for trigger in ("emoji pack", "chat sticker", "reaction sticker", "表情包"):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, frontmatter)
        self.assertIn("pet-image-pack", skill)
        self.assertIn("Mode A", skill)

    def test_emoji_reference_mirrors_default_captions_and_limits(self):
        reference = (
            ROOT / "skills/pet-image-skill/references/emoji-pack.md"
        ).read_text(encoding="utf-8")
        for caption in ('""', "哼!", "呜呜", "困…", "?!", "嘿嘿"):
            with self.subTest(caption=caption):
                self.assertIn(caption, reference)
        self.assertIn("1–16", reference)
        self.assertIn("transparent", reference.lower())

    def test_public_docs_expose_pack_cli_and_limitations(self):
        for name in ("README.md", "README.zh.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(name=name):
                self.assertIn("pet-image-pack", text)
                self.assertIn("transparent", text.lower())
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## [1.1.0]", changelog)
        self.assertIn("emoji pack", changelog.lower())

    def test_public_metadata_versions_and_descriptions_are_synchronized(self):
        for name in ("manifest.json", ".claude-plugin/plugin.json"):
            payload = json.loads((ROOT / name).read_text(encoding="utf-8"))
            with self.subTest(name=name):
                self.assertEqual(payload["version"], "1.1.0")
                self.assertIn("emoji", payload["description"].lower())
        marketplace = json.loads(
            (ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8")
        )
        self.assertIn("emoji", marketplace["plugins"][0]["description"].lower())
        agent = (
            ROOT / "skills/pet-image-skill/agents/openai.yaml"
        ).read_text(encoding="utf-8")
        self.assertIn("emoji", agent.lower())


if __name__ == "__main__":
    unittest.main()
