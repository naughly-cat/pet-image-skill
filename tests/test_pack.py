import base64
import io
import json
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pet_image_cli import pack  # noqa: E402


PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
PNG_SIGNATURE = PNG_BYTES[:8]


def write_png_stub(path: Path) -> Path:
    path.write_bytes(PNG_BYTES)
    return path


def write_emoji_data_dir(root: Path) -> Path:
    data_dir = root / "emoji-data"
    data_dir.mkdir()
    (data_dir / "emoji-library.json").write_text(
        json.dumps({
            "version": 1,
            "expressions": [
                {
                    "name": "自定义开心",
                    "emotion": "custom-happy",
                    "face": "custom bright smile with a tiny sparkle",
                    "text": "开心",
                },
                {
                    "name": "自定义困",
                    "emotion": "custom-sleepy",
                    "face": "custom sleepy eyelids with a small pillow",
                    "text": "困",
                },
            ],
        }, ensure_ascii=False),
        encoding="utf-8",
    )
    (data_dir / "emoji-templates.json").write_text(
        json.dumps({
            "version": 1,
            "templates": [
                {
                    "id": "custom-pack",
                    "name": "自定义包",
                    "description": "Custom data-dir smoke preset.",
                    "expressions": ["自定义开心", "自定义困"],
                }
            ],
        }, ensure_ascii=False),
        encoding="utf-8",
    )
    return data_dir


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
        # "自定义情绪" is in neither the library nor the bundled defaults, so it
        # falls back to the generic recipe that references the name.
        ns = pack.parse_pack_args(["--expressions", "开心, 自定义情绪 , 委屈"])
        self.assertEqual([e.name for e in ns.expressions], ["开心", "自定义情绪", "委屈"])
        # known name keeps the full recipe face
        self.assertEqual(ns.expressions[0].face, pack.DEFAULT_EXPRESSIONS[0].face)
        # unknown name gets a generic English face that references the name
        self.assertIn("自定义情绪", ns.expressions[1].face)

    def test_parse_custom_expression_resolves_via_library(self):
        # "摸鱼" is a curated library entry, so it resolves to the polished face/text
        # instead of the empty generic fallback.
        ns = pack.parse_pack_args(["--expressions", "摸鱼"])
        self.assertEqual(len(ns.expressions), 1)
        expr = ns.expressions[0]
        self.assertEqual(expr.name, "摸鱼")
        self.assertEqual(expr.text, "摸鱼")
        # the library face is richer than the generic fallback
        self.assertNotIn("a clear", expr.face)


class EmojiLibraryTests(unittest.TestCase):
    def test_library_loads_with_default_six_names(self):
        library = pack.load_emoji_library()
        names = {e.name for e in library}
        for default in pack.DEFAULT_EXPRESSIONS:
            self.assertIn(default.name, names)

    def test_library_defaults_are_byte_identical_to_bundled_code(self):
        # Backward-compat guarantee: the library recipes for the default six must
        # match the code-bundled DEFAULT_EXPRESSIONS exactly.
        library = {e.name: e for e in pack.load_emoji_library()}
        for default in pack.DEFAULT_EXPRESSIONS:
            self.assertEqual(library[default.name], default)

    def test_library_has_no_duplicate_names(self):
        names = [e.name for e in pack.load_emoji_library()]
        self.assertEqual(len(names), len(set(names)))

    def test_library_curated_entries_have_rich_faces(self):
        library = {e.name: e for e in pack.load_emoji_library()}
        # a curated entry (not in the bundled defaults) must carry a real face recipe
        self.assertIn("摸鱼", library)
        self.assertGreater(len(library["摸鱼"].face), 20)


class EmojiTemplateTests(unittest.TestCase):
    def test_list_templates_returns_at_least_four_themes(self):
        templates = pack.load_templates()
        ids = {t.id for t in templates}
        self.assertIn("office-worker", ids)
        self.assertIn("greetings", ids)
        self.assertIn("basic-emotions", ids)
        self.assertIn("festival-memes", ids)

    def test_resolve_template_by_id_and_by_name(self):
        by_id = pack.resolve_template("office-worker")
        self.assertEqual([e.name for e in by_id], ["摸鱼", "想下班", "爆肝", "周一综合征", "发薪日", "被Diss"])
        # name lookup is case-insensitive and matches the Chinese display name
        by_name = pack.resolve_template("职场打工人")
        self.assertEqual([e.name for e in by_name], [e.name for e in by_id])

    def test_resolve_template_joins_library_recipes(self):
        expressions = pack.resolve_template("greetings")
        # every expression carries a polished library face (not the generic fallback)
        for expr in expressions:
            self.assertNotIn("a clear", expr.face)

    def test_unknown_template_lists_available_ids_in_error(self):
        with self.assertRaisesRegex(ValueError, "office-worker"):
            pack.resolve_template("does-not-exist")

    def test_template_expression_count_within_limits(self):
        for template in pack.load_templates():
            count = len(template.expressions)
            self.assertGreaterEqual(count, 1)
            self.assertLessEqual(count, pack.MAX_EXPRESSIONS)

    def test_custom_data_dir_resolves_private_template_and_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = write_emoji_data_dir(Path(tmp))
            expressions = pack.resolve_template("custom-pack", data_dir=data_dir)
            self.assertEqual([e.name for e in expressions], ["自定义开心", "自定义困"])
            self.assertEqual(expressions[0].face, "custom bright smile with a tiny sparkle")


class TemplateCliTests(unittest.TestCase):
    def test_template_flag_sets_expressions(self):
        ns = pack.parse_pack_args(["--breed", "Shiba Inu", "--template", "greetings"])
        self.assertEqual([e.name for e in ns.expressions],
                         ["早安", "晚安", "谢谢", "对不起", "生日快乐", "恭喜"])

    def test_template_and_expressions_are_mutually_exclusive(self):
        with self.assertRaises(SystemExit):
            pack.parse_pack_args(["--template", "greetings", "--expressions", "开心"])

    def test_unknown_template_is_a_validation_error(self):
        # argparse does not validate the value; resolve happens in validate_pack_args
        ns = pack.parse_pack_args(["--breed", "Shiba Inu", "--template", "nope"])
        with self.assertRaisesRegex(ValueError, "office-worker"):
            pack.validate_pack_args(ns)

    def test_template_resolves_into_valid_expression_count(self):
        ns = pack.parse_pack_args(["--breed", "Shiba Inu", "--template", "office-worker"])
        size = pack.validate_pack_args(ns)
        self.assertEqual(size, "1024x1024")
        self.assertEqual(len(ns.expressions), 6)

    def test_list_templates_action_prints_all_and_exits_zero(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
             "--list-templates"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("office-worker", result.stdout)
        self.assertIn("职场打工人", result.stdout)

    def test_list_templates_uses_custom_data_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = write_emoji_data_dir(Path(tmp))
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
                    "--data-dir",
                    str(data_dir),
                    "--list-templates",
                ],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("custom-pack", result.stdout)
        self.assertIn("自定义包", result.stdout)
        self.assertNotIn("office-worker", result.stdout)

    def test_data_dir_does_not_stick_between_parse_calls(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = write_emoji_data_dir(Path(tmp))
            custom = pack.parse_pack_args([
                "--breed", "Shiba Inu",
                "--data-dir", str(data_dir),
                "--template", "custom-pack",
            ])
        self.assertEqual([e.name for e in custom.expressions], ["自定义开心", "自定义困"])

        default = pack.parse_pack_args(["--breed", "Shiba Inu", "--template", "greetings"])
        self.assertEqual(
            [e.name for e in default.expressions],
            ["早安", "晚安", "谢谢", "对不起", "生日快乐", "恭喜"],
        )

    def test_missing_custom_data_dir_is_a_concise_cli_error(self):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
                "--data-dir",
                str(ROOT / "missing-emoji-data"),
                "--list-templates",
            ],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("emoji data directory not found", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_template_data_dir_error_is_not_hidden_by_identity_validation(self):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
                "--data-dir",
                str(ROOT / "missing-emoji-data"),
                "--template",
                "custom-pack",
            ],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("emoji data directory not found", result.stderr)
        self.assertNotIn("--image or --breed", result.stderr)

    def test_malformed_custom_data_is_a_concise_cli_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "bad-data"
            data_dir.mkdir()
            (data_dir / "emoji-templates.json").write_text("{bad json", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
                    "--data-dir",
                    str(data_dir),
                    "--list-templates",
                ],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid JSON", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class PackValidationTests(unittest.TestCase):
    def test_requires_reference_image_or_breed(self):
        with self.assertRaisesRegex(ValueError, "--image or --breed"):
            pack.validate_pack_args(pack.parse_pack_args([]))

    def test_rejects_empty_and_oversized_expression_sets(self):
        with self.assertRaisesRegex(ValueError, "at least one expression"):
            pack.validate_pack_args(
                pack.parse_pack_args(
                    ["--breed", "Shiba Inu", "--expressions", ","]
                )
            )
        names = ",".join(f"表情{i}" for i in range(17))
        with self.assertRaisesRegex(ValueError, "at most 16"):
            pack.validate_pack_args(
                pack.parse_pack_args(
                    ["--breed", "Shiba Inu", "--expressions", names]
                )
            )

    def test_accepts_only_valid_square_pack_sizes(self):
        valid = (
            ("square", "1024x1024"),
            ("1k", "1024x1024"),
            ("2k", "2048x2048"),
        )
        for value, expected in valid:
            with self.subTest(value=value):
                args = pack.parse_pack_args(
                    ["--breed", "Shiba Inu", "--size", value]
                )
                self.assertEqual(pack.validate_pack_args(args), expected)

        for value in (
            "banana", "portrait", "100x100", "1024x1536", "1025x1025"
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                pack.validate_pack_args(
                    pack.parse_pack_args(
                        ["--breed", "Shiba Inu", "--size", value]
                    )
                )

    def test_validates_reference_extension_magic_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = root / "missing.png"
            with self.assertRaisesRegex(ValueError, "not found"):
                pack.validate_pack_args(
                    pack.parse_pack_args(["-i", str(missing)])
                )

            unsupported = root / "pet.txt"
            unsupported.write_bytes(PNG_SIGNATURE)
            with self.assertRaisesRegex(ValueError, "unsupported image format"):
                pack.validate_pack_args(
                    pack.parse_pack_args(["-i", str(unsupported)])
                )

            mismatch = root / "pet.png"
            mismatch.write_bytes(b"not-an-image")
            with self.assertRaisesRegex(ValueError, "does not match"):
                pack.validate_pack_args(
                    pack.parse_pack_args(["-i", str(mismatch)])
                )

            oversized = root / "large.png"
            with oversized.open("wb") as handle:
                handle.write(PNG_SIGNATURE)
                handle.seek(pack.MAX_REFERENCE_IMAGE_BYTES)
                handle.write(b"x")
            with self.assertRaisesRegex(ValueError, "larger than 50 MiB"):
                pack.validate_pack_args(
                    pack.parse_pack_args(["-i", str(oversized)])
                )

    def test_expression_slug_and_containment_are_safe(self):
        self.assertEqual(
            pack.safe_filename_slug("foo/../../escaped"), "foo-escaped"
        )
        self.assertEqual(pack.safe_filename_slug("开心 😊"), "开心")
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            with self.assertRaisesRegex(ValueError, "outside output directory"):
                pack.ensure_within_directory(Path(tmp) / "escaped.png", out_dir)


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
        self.assertIn("one character only", prompt.lower())
        self.assertIn("safe margins", prompt.lower())
        self.assertNotIn("changing only the emotion", prompt.lower())

    def test_no_text_omits_caption_guidance(self):
        expr = pack.DEFAULT_EXPRESSIONS[0]  # 开心, no text
        prompt = pack.expression_prompt(expr)
        self.assertNotIn("Chinese caption", prompt)


class ResolveAnchorTests(unittest.TestCase):
    def test_uses_reference_image_without_api(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            write_png_stub(ref)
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

    def test_generated_anchor_uses_requested_extension(self):
        ns = pack.parse_pack_args(["--breed", "Shiba Inu", "--format", "jpeg"])
        response = types.SimpleNamespace(
            data=[types.SimpleNamespace(b64_json="eA==", url=None)]
        )
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(pack.pet_cli, "call_api", return_value=response), \
             mock.patch.object(pack.pet_cli, "write_outputs", return_value=[]) as write:
            with self.assertRaisesRegex(RuntimeError, "failed to write"):
                pack.resolve_anchor(ns, Path(tmp))
        self.assertEqual(write.call_args.args[1].suffix, ".jpeg")

    def test_empty_anchor_response_has_clear_error(self):
        ns = pack.parse_pack_args(["--breed", "Shiba Inu"])
        response = types.SimpleNamespace(data=[])
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(pack.pet_cli, "call_api", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "API returned no anchor image"):
                pack.resolve_anchor(ns, Path(tmp))

    def test_character_sheet_prompt_is_neutral_full_body(self):
        prompt = pack.character_sheet_prompt("Shiba Inu", "curled tail")
        self.assertIn("full-body", prompt)
        self.assertNotIn("head and shoulders", prompt)


class ComposeSheetTests(unittest.TestCase):
    def test_makes_grid_from_tiles(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            tiles = []
            for i in range(4):
                p = Path(tmp) / f"t{i}.png"
                Image.new("RGB", (50, 50), (i * 60, 0, 0)).save(p)
                tiles.append(p)
            out = Path(tmp) / "sheet.png"
            result = pack.compose_sheet(tiles, out, tile=50, gap=4)
            self.assertTrue(result.exists())
            with Image.open(result) as sheet:
                self.assertEqual(sheet.size, (112, 112))

    def test_does_not_overwrite_existing_sheet(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            tile = Path(tmp) / "tile.png"
            Image.new("RGB", (10, 10), "red").save(tile)
            out = Path(tmp) / "pack-contact-sheet.png"
            out.write_bytes(b"existing")
            result = pack.compose_sheet([tile], out, tile=10, gap=2)
            self.assertEqual(out.read_bytes(), b"existing")
            self.assertNotEqual(result, out)
            self.assertTrue(result.exists())


class GeneratePackTests(unittest.TestCase):
    def _fakes(self, fail_on_emotion=None):
        calls = []

        def fake_call_api(args, request):
            calls.append(request["prompt"])
            if fail_on_emotion and fail_on_emotion in request["prompt"]:
                raise RuntimeError("boom")
            return types.SimpleNamespace(
                data=[types.SimpleNamespace(b64_json=base64.b64encode(PNG_BYTES).decode(), url=None)]
            )

        def fake_write_outputs(data, out_path, n):
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_bytes(PNG_BYTES)
            return [Path(out_path)]

        return fake_call_api, fake_write_outputs, calls

    def test_writes_each_expression_and_isolates_failure(self):
        fake_call, fake_write, calls = self._fakes(fail_on_emotion="angry")
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            write_png_stub(ref)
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
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "pet.png"
            write_png_stub(ref)
            out = Path(tmp) / "pack"
            ns = pack.parse_pack_args(["-i", str(ref), "-o", str(out), "--expressions", "开心,委屈"])
            with mock.patch.object(pack.pet_cli, "call_api", fake_call), \
                 mock.patch.object(pack.pet_cli, "write_outputs", fake_write):
                result = pack.generate_pack(ns)
            self.assertIsNotNone(result.sheet)
            self.assertTrue(result.sheet.exists())

    def test_custom_expression_filename_stays_inside_output_directory(self):
        fake_call, fake_write, _ = self._fakes()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref = write_png_stub(root / "pet.png")
            out = root / "pack"
            ns = pack.parse_pack_args([
                "-i", str(ref), "-o", str(out), "--no-sheet",
                "--expressions", "foo/../../escaped",
            ])
            with mock.patch.object(pack.pet_cli, "call_api", fake_call), \
                 mock.patch.object(pack.pet_cli, "write_outputs", fake_write):
                result = pack.generate_pack(ns)
            self.assertEqual(len(result.written), 1)
            result.written[0].resolve().relative_to(out.resolve())
            self.assertNotIn("..", result.written[0].parts)

    def test_dry_run_does_not_create_output_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "not-created"
            ns = pack.parse_pack_args([
                "--breed", "Shiba Inu", "-o", str(out), "--dry-run",
                "--expressions", "开心", "--format", "jpeg",
            ])
            with redirect_stdout(io.StringIO()):
                result = pack.generate_pack(ns)
            self.assertFalse(out.exists())
            self.assertEqual(result.anchor.suffix, ".jpeg")

    def test_default_output_directories_do_not_collide(self):
        self.assertNotEqual(pack._default_out_dir(), pack._default_out_dir())

    def test_reports_progress_before_each_expression(self):
        fake_call, fake_write, _ = self._fakes()
        with tempfile.TemporaryDirectory() as tmp:
            ref = write_png_stub(Path(tmp) / "pet.png")
            ns = pack.parse_pack_args([
                "-i", str(ref), "-o", str(Path(tmp) / "pack"), "--no-sheet",
                "--expressions", "开心,生气",
            ])
            stdout = io.StringIO()
            with mock.patch.object(pack.pet_cli, "call_api", fake_call), \
                 mock.patch.object(pack.pet_cli, "write_outputs", fake_write), \
                 redirect_stdout(stdout):
                pack.generate_pack(ns)
            self.assertIn("[1/2] 开心", stdout.getvalue())
            self.assertIn("[2/2] 生气", stdout.getvalue())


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

    def test_validation_error_is_concise_without_traceback(self):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "skills" / "pet-image-skill" / "scripts" / "pack.py"),
                "--dry-run",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
