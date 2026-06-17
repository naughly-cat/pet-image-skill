import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PetImageCliTests(unittest.TestCase):
    def run_cli(self, *args):
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        return subprocess.run(
            [sys.executable, "-m", "pet_image_cli.cli", *args],
            cwd=ROOT,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def test_dry_run_generation_reports_generations_endpoint(self):
        result = self.run_cli(
            "--dry-run",
            "-p",
            "make a soft studio avatar",
            "--preset",
            "avatar",
            "--breed",
            "Shiba Inu",
            "--pet-name",
            "Mochi",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["endpoint"], "generations")
        self.assertEqual(payload["size"], "1024x1536")
        self.assertIn("Shiba Inu", payload["prompt"])
        self.assertIn("Mochi", payload["prompt"])
        self.assertIn("avatar", payload["preset"])

    def test_dry_run_reference_image_routes_to_edits_endpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            ref.write_bytes(b"fake image bytes")

            result = self.run_cli(
                "--dry-run",
                "-p",
                "turn this pet into a sticker",
                "-i",
                str(ref),
                "--preset",
                "sticker",
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["endpoint"], "edits")
        self.assertEqual(payload["images"], [str(ref)])
        self.assertIn("preserve the pet's identity", payload["prompt"])

    def test_mask_requires_reference_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            mask = Path(tmp) / "mask.png"
            mask.write_bytes(b"fake mask bytes")

            result = self.run_cli(
                "--dry-run",
                "-p",
                "replace background",
                "-m",
                str(mask),
            )

        self.assertEqual(result.returncode, 2)
        self.assertIn("--mask requires at least one --image", result.stderr)

    def test_missing_reference_image_fails_before_api_call(self):
        result = self.run_cli(
            "--dry-run",
            "-p",
            "turn this pet into a wallpaper",
            "-i",
            "missing-pet.png",
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("--image not found", result.stderr)


if __name__ == "__main__":
    unittest.main()
