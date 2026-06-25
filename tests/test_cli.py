import base64
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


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
            ref.write_bytes(b"\x89PNG\r\n\x1a\nvalid stub")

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

    def test_invalid_size_rejected_before_api_call(self):
        from pet_image_cli.cli import resolve_size  # noqa: F401  (ensures import path works)

        result = self.run_cli("--dry-run", "-p", "x", "--size", "garbagex")

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("--size", result.stderr.lower())

    def test_gpt_image_2_size_constraints(self):
        from pet_image_cli.cli import validate_resolved_size

        self.assertEqual(validate_resolved_size("1024x1024"), (1024, 1024))
        for value in ("100x100", "1025x1024", "4096x4096", "4096x1024"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_resolved_size(value)

    def _b64_item(self, payload: bytes) -> SimpleNamespace:
        return SimpleNamespace(b64_json=base64.b64encode(payload).decode(), url=None)

    def test_write_outputs_does_not_overwrite_existing_file(self):
        from pet_image_cli.cli import write_outputs

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "single.png"
            out.write_bytes(b"original")

            written = write_outputs([self._b64_item(b"new")], out, 1)

            self.assertEqual(out.read_bytes(), b"original")
            self.assertEqual(len(written), 1)
            self.assertNotEqual(written[0], out)
            self.assertTrue(written[0].exists())

    def test_write_outputs_batch_first_image_at_bare_path(self):
        from pet_image_cli.cli import write_outputs

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "batch.png"
            items = [self._b64_item(bytes([i])) for i in range(3)]

            written = write_outputs(items, out, 3)

            self.assertEqual(written[0], out)
            self.assertEqual(written[1].name, "batch_1.png")
            self.assertEqual(written[2].name, "batch_2.png")
            self.assertEqual(out.read_bytes(), b"\x00")

    def test_download_refuses_non_https_url(self):
        from pet_image_cli.cli import download_image

        with self.assertRaises(ValueError):
            download_image("file:///etc/passwd")

    @staticmethod
    def _load_generate():
        import importlib.util

        path = ROOT / "skills" / "pet-image-skill" / "scripts" / "generate.py"
        spec = importlib.util.spec_from_file_location("pet_image_generate", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_find_local_src_locates_src_in_vendored_layout(self):
        gen = self._load_generate()
        with tempfile.TemporaryDirectory() as tmp:
            # Vendored depth: <tmp>/skills/acme/pet-image-skill/scripts/generate.py
            script_dir = Path(tmp) / "skills" / "acme" / "pet-image-skill" / "scripts"
            script_dir.mkdir(parents=True)
            script = script_dir / "generate.py"
            src_cli = Path(tmp) / "src" / "pet_image_cli" / "cli.py"
            src_cli.parent.mkdir(parents=True)
            src_cli.write_text("# stub")

            found = gen.find_local_src(script.resolve())

            self.assertIsNotNone(found)
            self.assertEqual(found, (Path(tmp) / "src").resolve())

    def test_build_delegate_command_inserts_separator(self):
        gen = self._load_generate()
        cmd = gen.build_delegate_command(
            ["uvx", "--from", "URL", "pet-image"],
            ["-p", "hi", "--size", "square"],
        )
        self.assertEqual(
            cmd,
            ["uvx", "--from", "URL", "pet-image", "--", "-p", "hi", "--size", "square"],
        )


if __name__ == "__main__":
    unittest.main()
