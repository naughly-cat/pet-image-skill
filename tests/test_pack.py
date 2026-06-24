import base64
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "skills" / "pet-image-skill" / "scripts"))

import pack  # noqa: E402


class PackParsingTests(unittest.TestCase):
    def test_default_expressions_are_six_known_set(self):
        self.assertEqual(
            [e.name for e in pack.DEFAULT_EXPRESSIONS],
            ["开心", "生气", "委屈", "困", "震惊", "调皮"],
        )

    def test_parse_pack_args_defaults(self):
        ns = pack.parse_pack_args([])
        self.assertEqual(len(ns.expressions), 6)
        self.assertEqual(ns.expressions[0].name, "开心")
        self.assertEqual(ns.size, "square")
        self.assertEqual(ns.quality, "high")
        self.assertEqual(ns.output_format, "png")
        self.assertTrue(ns.sheet)
        self.assertIsNone(ns.out_dir)
        self.assertIsNone(ns.image)

    def test_parse_custom_expressions_known_and_unknown(self):
        ns = pack.parse_pack_args(["--expressions", "开心, 摸鱼 , 委屈"])
        self.assertEqual([e.name for e in ns.expressions], ["开心", "摸鱼", "委屈"])
        # known name keeps the full recipe face
        self.assertEqual(ns.expressions[0].face, pack.DEFAULT_EXPRESSIONS[0].face)
        # unknown name gets a generic English face that references the name
        self.assertIn("摸鱼", ns.expressions[1].face)


class ExpressionPromptTests(unittest.TestCase):
    def test_includes_identity_expression_breed_text_and_guard(self):
        expr = pack.DEFAULT_EXPRESSIONS[1]  # 生气, text "哼!"
        prompt = pack.expression_prompt(expr, breed="Shiba Inu")
        self.assertIn("Shiba Inu", prompt)        # breed
        self.assertIn("angry", prompt)             # emotion
        self.assertIn("furrowed brow", prompt)     # face fragment
        self.assertIn("identity", prompt.lower())  # identity-preservation clause
        self.assertIn("哼!", prompt)               # baked caption
        self.assertIn("legible", prompt.lower())   # text guidance
        self.assertIn("limb", prompt.lower())      # anatomy guard

    def test_no_text_omits_caption_guidance(self):
        expr = pack.DEFAULT_EXPRESSIONS[0]  # 开心, no text
        prompt = pack.expression_prompt(expr)
        self.assertNotIn("Chinese caption", prompt)


class ResolveAnchorTests(unittest.TestCase):
    def test_uses_reference_image_without_api(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            ref.write_bytes(b"x")
            ns = pack.parse_pack_args(["-i", str(ref)])
            with mock.patch.object(pack.pet_cli, "call_api") as m:
                anchor = pack.resolve_anchor(ns, Path(tmp) / "out")
                m.assert_not_called()
            self.assertEqual(anchor.path, ref.resolve())
            self.assertFalse(anchor.generated)

    def test_generates_character_sheet_when_no_photo(self):
        def fake_call_api(args, request):
            return types.SimpleNamespace(
                data=[types.SimpleNamespace(b64_json=base64.b64encode(b"sheet").decode(), url=None)]
            )

        def fake_write_outputs(data, out_path, n):
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_bytes(b"sheet")
            return [Path(out_path)]

        with tempfile.TemporaryDirectory() as tmp:
            ns = pack.parse_pack_args(["--breed", "Shiba Inu", "--markers", "red coat, white bib"])
            with mock.patch.object(pack.pet_cli, "call_api", fake_call_api), \
                 mock.patch.object(pack.pet_cli, "write_outputs", fake_write_outputs):
                anchor = pack.resolve_anchor(ns, Path(tmp) / "out")
            self.assertTrue(anchor.generated)
            self.assertTrue(anchor.path.exists())
            self.assertEqual(anchor.path.read_bytes(), b"sheet")


class ComposeSheetTests(unittest.TestCase):
    def test_makes_grid_from_tiles(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        with tempfile.TemporaryDirectory() as tmp:
            tiles = []
            for i in range(4):
                p = Path(tmp) / f"t{i}.png"
                Image.new("RGB", (50, 50), (i * 60, 0, 0)).save(p)
                tiles.append(p)
            out = Path(tmp) / "sheet.png"
            result = pack.compose_sheet(tiles, out, tile=50, gap=4)
            self.assertTrue(result.exists())
            w, h = Image.open(result).size
            self.assertGreater(w, 50)
            self.assertGreater(h, 50)

    def test_raises_without_pillow(self):
        try:
            import PIL  # noqa: F401
            self.skipTest("Pillow is installed; cannot exercise the missing-path")
        except ImportError:
            with self.assertRaises(RuntimeError):
                pack.compose_sheet([Path("x.png")], Path("out.png"))


class GeneratePackTests(unittest.TestCase):
    def _fakes(self, fail_on_emotion=None):
        calls = []

        def fake_call_api(args, request):
            calls.append(request["prompt"])
            if fail_on_emotion and fail_on_emotion in request["prompt"]:
                raise RuntimeError("boom")
            return types.SimpleNamespace(
                data=[types.SimpleNamespace(b64_json=base64.b64encode(b"img").decode(), url=None)]
            )

        def fake_write_outputs(data, out_path, n):
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_bytes(b"img")
            return [Path(out_path)]

        return fake_call_api, fake_write_outputs, calls

    def test_writes_each_expression_and_isolates_failure(self):
        fake_call, fake_write, calls = self._fakes(fail_on_emotion="angry")
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            ref.write_bytes(b"x")
            out = Path(tmp) / "pack"
            ns = pack.parse_pack_args([
                "-i", str(ref), "-o", str(out), "--no-sheet",
                "--expressions", "开心,生气,委屈",
            ])
            with mock.patch.object(pack.pet_cli, "call_api", fake_call), \
                 mock.patch.object(pack.pet_cli, "write_outputs", fake_write):
                result = pack.generate_pack(ns)
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(result.written), 2)   # 开心, 委屈
            self.assertEqual(len(result.failed), 1)    # 生气
            self.assertIn("生气", result.failed[0])
            self.assertFalse(result.anchor_generated)

    def test_composes_sheet_when_requested(self):
        fake_call, fake_write, _ = self._fakes()
        try:
            from PIL import Image  # noqa: F401
        except ImportError:
            self.skipTest("Pillow not installed")
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            ref.write_bytes(b"x")
            out = Path(tmp) / "pack"
            ns = pack.parse_pack_args(["-i", str(ref), "-o", str(out), "--expressions", "开心,委屈"])
            with mock.patch.object(pack.pet_cli, "call_api", fake_call), \
                 mock.patch.object(pack.pet_cli, "write_outputs", fake_write):
                result = pack.generate_pack(ns)
            self.assertIsNotNone(result.sheet)
            self.assertTrue(result.sheet.exists())


class MainSmokeTests(unittest.TestCase):
    def test_cli_dry_run_prints_plan_without_api(self):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
                "--dry-run",
                "--breed", "Shiba Inu",
                "--expressions", "开心,生气",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("anchor:", result.stdout)
        self.assertIn("开心", result.stdout)
        self.assertIn("prompt:", result.stdout)


if __name__ == "__main__":
    unittest.main()
