# Pet Emoji Pack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a 表情包 (chat sticker pack) generator that produces N expressions of one consistent pet character as individual square PNGs plus a contact sheet.

**Architecture:** A new `scripts/pack.py` orchestrator imports and calls functions from the existing `pet_image_cli.cli` (no API plumbing duplicated, `cli.py` unchanged). Identity consistency comes from one anchor image — either a user photo (`-i`) or an auto-generated character sheet — referenced by every expression's edit call. Skill-layer knowledge lives in a new `references/emoji-pack.md`.

**Tech Stack:** Python 3.11+, argparse, `pet_image_cli.cli` (openai SDK), Pillow (optional, lazy import for the contact sheet only).

## Global Constraints

- Python >= 3.11 (per `pyproject.toml`).
- `cli.py` and `generate.py` are **not modified** by this plan.
- `pack.py` lives at `skills/pet-image-skill/scripts/pack.py` (peer of `generate.py`).
- Pillow is an **optional** dependency: import lazily; if missing, skip the contact sheet and still deliver N images.
- English prompt fragments for GPT Image 2; Chinese only for the baked-in caption text.
- TDD: every code task writes the failing test first, watches it fail, implements minimally, watches it pass, then commits.
- Run the prompt validator after doc edits: `npm run validate` must stay green (30/30). `emoji-pack.md` is not a `no*.md` template so the validator ignores it.
- Branch: `feature/emoji-pack` (already created, based on `fix/review-p0-p1`).
- Test command: `python3 -m unittest discover -s tests -v` (the existing harness).

## File Structure

| Action | Path | Responsibility |
|---|---|---|
| Create | `skills/pet-image-skill/scripts/pack.py` | Orchestrator: args, expressions, anchor, per-expression generation, contact sheet, CLI. |
| Create | `tests/test_pack.py` | Unit tests for pack.py (monkeypatch `pet_cli.call_api`/`write_outputs`). |
| Create | `skills/pet-image-skill/references/emoji-pack.md` | Skill-layer doc: recipe, consistency rules, text guidance, CLI shape, Mode A/B/C note. |
| Modify | `skills/pet-image-skill/SKILL.md` | Add `emoji-pack` to classification + reference loading. |
| Modify | `package.json` | Add `pack:dry-run` npm script. |

`pack.py` internal units (one responsibility each): `_add_local_src_to_path` (bootstrap), `Expression`/`DEFAULT_EXPRESSIONS`/`parse_expression_names`/`resolve_expressions` (data), `parse_pack_args` (CLI), `expression_prompt` (per-expression text), `character_sheet_prompt` + `resolve_anchor` (identity), `compose_sheet` (PIL grid), `PackResult` + `_ns` + `_default_out_dir` + `generate_pack` + `_dry_run_plan` (orchestration), `main` (entry).

---

### Task 1: Scaffold pack.py — bootstrap, Expression data, parsing

**Files:**
- Create: `skills/pet-image-skill/scripts/pack.py`
- Create: `tests/test_pack.py`

**Interfaces:**
- Produces: `Expression(name, emotion, face, text="")` dataclass; `DEFAULT_EXPRESSIONS: list[Expression]`; `parse_expression_names(text: str|None) -> list[str]`; `resolve_expressions(names: list[str]) -> list[Expression]`; `parse_pack_args(argv=None) -> argparse.Namespace` whose `.expressions` is `list[Expression]`, plus `.image/.breed/.markers/.out_dir/.size/.quality/.output_format/.sheet/.dry_run`. Module exposes `pet_cli` (the imported `pet_image_cli.cli`).

- [ ] **Step 1: Write the failing test**

Create `tests/test_pack.py`:
```python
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


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_pack -v`
Expected: FAIL / ERROR — `ModuleNotFoundError: No module named 'pack'` (file does not exist yet).

- [ ] **Step 3: Write minimal implementation**

Create `skills/pet-image-skill/scripts/pack.py`:
```python
#!/usr/bin/env python3
"""Emoji-pack (表情包) generator for pet-image-skill.

Produces N expressions of one consistent pet character as individual square
images plus an optional contact sheet. Identity consistency comes from a
single anchor image referenced by every expression edit. Reuses
pet_image_cli.cli for the actual API/IO; this module only orchestrates.
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


def _add_local_src_to_path() -> None:
    """Locate pet_image_cli whether run from a repo checkout or a copied skill.

    Parity with scripts/generate.py: walk upward for src/pet_image_cli/cli.py.
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "src" / "pet_image_cli" / "cli.py").is_file():
            sys.path.insert(0, str(parent / "src"))
            return


_add_local_src_to_path()

from pet_image_cli import cli as pet_cli  # noqa: E402


@dataclass(frozen=True)
class Expression:
    name: str        # Chinese label, e.g. "开心"
    emotion: str     # English emotion, e.g. "happy"
    face: str        # English prompt fragment for face/body
    text: str = ""   # optional short Chinese caption baked into the image


DEFAULT_EXPRESSIONS: list[Expression] = [
    Expression("开心", "happy", "beaming open-mouth smile, happy squinted eyes, joyful bounce"),
    Expression("生气", "angry", "furrowed brow, puffed cheeks, tiny angry puff, arms-crossed pout", "哼!"),
    Expression("委屈", "wronged", "big teary puppy eyes, pouty lip, head tilted down, slightly watery eyes", "呜呜"),
    Expression("困", "sleepy", 'half-closed droopy eyes, a small "Z" floating nearby, slumped and nodding off', "困…"),
    Expression("震惊", "shocked", "wide round eyes, tiny open mouth, startled frozen pose", "?!"),
    Expression("调皮", "smug", "one-eyed wink, playful smirk, cheeky mischievous pose", "嘿嘿"),
]

_BY_NAME = {e.name: e for e in DEFAULT_EXPRESSIONS}


def parse_expression_names(text: str | None) -> list[str]:
    if not text:
        return [e.name for e in DEFAULT_EXPRESSIONS]
    return [n.strip() for n in text.split(",") if n.strip()]


def resolve_expressions(names: list[str]) -> list[Expression]:
    out: list[Expression] = []
    for n in names:
        if n in _BY_NAME:
            out.append(_BY_NAME[n])
        else:
            out.append(Expression(n, n, f"a clear {n} expression, expressive face and body language"))
    return out


def parse_pack_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pet-image-pack",
        description="Generate a 表情包 (emoji pack) of one consistent pet character.",
    )
    parser.add_argument("-i", "--image", type=Path, help="Reference pet photo to use as the identity anchor.")
    parser.add_argument("--breed", help="Breed/species marker (used when generating a character sheet, or to reinforce identity).")
    parser.add_argument("--markers", help="Comma-separated signature features (used when generating a character sheet).")
    parser.add_argument("--expressions", help="Comma-separated expression names (default: 开心,生气,委屈,困,震惊,调皮).")
    parser.add_argument("-o", "--out-dir", type=Path, help="Output directory (default: ./pet-image-output/emoji-pack-<ts>/).")
    parser.add_argument("--size", default="square", help="Size shortcut or WxH literal (default: square).")
    parser.add_argument("--quality", default="high", choices=["auto", "low", "medium", "high"])
    parser.add_argument("--format", dest="output_format", default="png", choices=["png", "jpeg", "webp"])
    parser.add_argument(
        "--sheet",
        dest="sheet",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Composite a contact sheet (default on; use --no-sheet to skip).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without calling the API.")
    args = parser.parse_args(argv)
    args.expressions = resolve_expressions(parse_expression_names(args.expressions))
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_pack_args(argv)
    raise NotImplementedError  # wired in Task 6


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_pack -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit**

```bash
git add skills/pet-image-skill/scripts/pack.py tests/test_pack.py
git commit -m "feat(pack): scaffold pack.py with expression data and arg parsing"
```

---

### Task 2: expression_prompt — per-expression prompt assembly

**Files:**
- Modify: `skills/pet-image-skill/scripts/pack.py`
- Modify: `tests/test_pack.py`

**Interfaces:**
- Consumes: `Expression` from Task 1.
- Produces: `expression_prompt(expr: Expression, breed: str | None = None) -> str`.

- [ ] **Step 1: Write the failing test**

Add to `tests/test_pack.py` (new class):
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_pack.ExpressionPromptTests -v`
Expected: FAIL — `AttributeError: module 'pack' has no attribute 'expression_prompt'`.

- [ ] **Step 3: Write minimal implementation**

Add to `pack.py` (above `main`):
```python
IDENTITY_CLAUSE = (
    "Use the reference image as the identity anchor; preserve the pet's markings, "
    "face shape, coat colors, ear shape, eye color, body proportions, and recognizable "
    "look while changing only the emotion."
)
STYLE_CLAUSE = (
    "cute chibi sticker style, big expressive head, simple flat background, bold clean "
    "outlines, centered square composition."
)
ANATOMY_GUARD = (
    "correct number of limbs and paws, no extra or fused digits, no warped facial "
    "features, clean readable silhouette."
)
TEXT_GUIDE = "short Chinese caption, large bold clear characters, high contrast, fully legible"


def expression_prompt(expr: Expression, breed: str | None = None) -> str:
    parts: list[str] = [f"The pet shows a {expr.emotion} ({expr.name}) mood: {expr.face}."]
    if breed:
        parts.append(f"The pet is a {breed}; keep its breed-accurate features.")
    parts.append(IDENTITY_CLAUSE)
    parts.append(STYLE_CLAUSE)
    if expr.text:
        parts.append(f'Include the Chinese text "{expr.text}" as a {TEXT_GUIDE}.')
    parts.append(ANATOMY_GUARD)
    return " ".join(parts)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_pack.ExpressionPromptTests -v`
Expected: PASS (2 tests).

- [ ] **Step 5: Commit**

```bash
git add skills/pet-image-skill/scripts/pack.py tests/test_pack.py
git commit -m "feat(pack): assemble per-expression prompts with identity, text, anatomy guard"
```

---

### Task 3: resolve_anchor — reference photo or generated character sheet

**Files:**
- Modify: `skills/pet-image-skill/scripts/pack.py`
- Modify: `tests/test_pack.py`

**Interfaces:**
- Consumes: `pet_cli.call_api`, `pet_cli.write_outputs`, `pet_cli.DEFAULT_MODEL`, `pet_cli.resolve_size`; `parse_pack_args` output.
- Produces: `character_sheet_prompt(breed, markers) -> str`; `AnchorResult(path: Path, generated: bool)`; `resolve_anchor(args, out_dir: Path) -> AnchorResult`.

- [ ] **Step 1: Write the failing test**

Add to `tests/test_pack.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_pack.ResolveAnchorTests -v`
Expected: FAIL — `AttributeError: module 'pack' has no attribute 'resolve_anchor'`.

- [ ] **Step 3: Write minimal implementation**

Add to `pack.py` (above `main`):
```python
@dataclass(frozen=True)
class AnchorResult:
    path: Path
    generated: bool


def character_sheet_prompt(breed: str | None, markers: str | None) -> str:
    subject = f"a {breed}" if breed else "a pet"
    marker_clause = f" Signature features: {markers}." if markers else ""
    return (
        f"Neutral character sheet (定妆照) of {subject}, front-facing, head and shoulders "
        f"centered, calm neutral expression, clean plain white background, even soft studio "
        f"lighting.{marker_clause} This image is an identity reference, so capture the pet's "
        "exact markings, coat colors, eye color, ear shape, and proportions clearly. "
        "Anatomically correct."
    )


def _ns(**overrides: Any) -> argparse.Namespace:
    """Minimal argparse.Namespace for pet_cli.call_api (reads a fixed attribute set)."""
    base: dict[str, Any] = dict(
        model=pet_cli.DEFAULT_MODEL, quality="high", n=1, background=None,
        moderation="low", output_format="png", output_compression=None,
        user=None, image=[], mask=None,
    )
    base.update(overrides)
    return argparse.Namespace(**base)


def resolve_anchor(args: argparse.Namespace, out_dir: Path) -> AnchorResult:
    if args.image:
        if not args.image.is_file():
            raise FileNotFoundError(f"anchor image not found: {args.image}")
        return AnchorResult(args.image.resolve(), generated=False)

    size = pet_cli.resolve_size("square", None)
    request = {
        "endpoint": "generations",
        "prompt": character_sheet_prompt(args.breed, args.markers),
        "size": size,
    }
    api_args = _ns(quality=args.quality, output_format=args.output_format, moderation="low")
    out_path = out_dir / "character-sheet.png"
    response = pet_cli.call_api(api_args, request)
    written = pet_cli.write_outputs(response.data, out_path, 1)
    return AnchorResult(written[0], generated=True)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_pack.ResolveAnchorTests -v`
Expected: PASS (2 tests).

- [ ] **Step 5: Commit**

```bash
git add skills/pet-image-skill/scripts/pack.py tests/test_pack.py
git commit -m "feat(pack): resolve identity anchor from photo or generated character sheet"
```

---

### Task 4: compose_sheet — PIL contact sheet (optional dependency)

**Files:**
- Modify: `skills/pet-image-skill/scripts/pack.py`
- Modify: `tests/test_pack.py`

**Interfaces:**
- Produces: `compose_sheet(images: list[Path], out: Path, cols: int | None = None, tile: int = 512, gap: int = 8) -> Path`.

- [ ] **Step 1: Write the failing test**

Add to `tests/test_pack.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_pack.ComposeSheetTests -v`
Expected: FAIL — `AttributeError: module 'pack' has no attribute 'compose_sheet'`.

- [ ] **Step 3: Write minimal implementation**

Add to `pack.py` (above `main`):
```python
def compose_sheet(
    images: list[Path],
    out: Path,
    cols: int | None = None,
    tile: int = 512,
    gap: int = 8,
) -> Path:
    """Grid-composite the generated tiles into one contact sheet (no text labels)."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required for the contact sheet: pip install pillow") from exc
    if not images:
        raise ValueError("no images to compose")
    n = len(images)
    cols = cols or max(1, math.ceil(math.sqrt(n)))
    rows = math.ceil(n / cols)
    cell = tile + gap
    canvas = Image.new("RGB", (cols * cell + gap, rows * cell + gap), "white")
    for idx, img_path in enumerate(images):
        r, c = divmod(idx, cols)
        im = Image.open(img_path).convert("RGB").resize((tile, tile))
        canvas.paste(im, (gap + c * cell, gap + r * cell))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    return out
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_pack.ComposeSheetTests -v`
Expected: PASS (2 tests; the second skips if Pillow is installed — that is correct).

- [ ] **Step 5: Commit**

```bash
git add skills/pet-image-skill/scripts/pack.py tests/test_pack.py
git commit -m "feat(pack): PIL contact-sheet compositer (optional dependency)"
```

---

### Task 5: generate_pack — orchestration with per-expression failure isolation

**Files:**
- Modify: `skills/pet-image-skill/scripts/pack.py`
- Modify: `tests/test_pack.py`

**Interfaces:**
- Consumes: `resolve_anchor`, `expression_prompt`, `compose_sheet`, `pet_cli.resolve_size`, `pet_cli.unique_path`, `pet_cli.call_api`, `pet_cli.write_outputs`.
- Produces: `PackResult(out_dir, anchor, anchor_generated, written, failed, sheet)`; `generate_pack(args) -> PackResult`.

- [ ] **Step 1: Write the failing test**

Add to `tests/test_pack.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_pack.GeneratePackTests -v`
Expected: FAIL — `AttributeError: module 'pack' has no attribute 'generate_pack'`.

- [ ] **Step 3: Write minimal implementation**

Add to `pack.py` (above `main`):
```python
@dataclass
class PackResult:
    out_dir: Path
    anchor: Path | None = None
    anchor_generated: bool = False
    written: list[Path] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    sheet: Path | None = None


def _default_out_dir() -> Path:
    stamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    return Path.cwd() / "pet-image-output" / f"emoji-pack-{stamp}"


def generate_pack(args: argparse.Namespace) -> PackResult:
    out_dir = (args.out_dir or _default_out_dir()).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    size = pet_cli.resolve_size(args.size, None)

    if args.dry_run:
        return _dry_run_plan(args, out_dir, size)

    anchor = resolve_anchor(args, out_dir)
    result = PackResult(out_dir=out_dir, anchor=anchor.path, anchor_generated=anchor.generated)

    for idx, expr in enumerate(args.expressions, start=1):
        target = pet_cli.unique_path(out_dir / f"pack-{idx:02d}-{expr.name}.{args.output_format}")
        request = {
            "endpoint": "edits",
            "prompt": expression_prompt(expr, breed=args.breed),
            "size": size,
        }
        api_args = _ns(
            quality=args.quality,
            output_format=args.output_format,
            image=[anchor.path],
            mask=None,
        )
        try:
            response = pet_cli.call_api(api_args, request)
            data = getattr(response, "data", None) or []
            if not data:
                raise RuntimeError("API returned no images")
            result.written.extend(pet_cli.write_outputs(data, target, 1))
        except Exception as exc:  # one bad expression must not kill the pack
            result.failed.append(f"{expr.name}: {exc}")

    if args.sheet and result.written:
        try:
            result.sheet = compose_sheet(result.written, out_dir / "pack-contact-sheet.png")
        except Exception as exc:
            print(f"warning: contact sheet skipped: {exc}", file=sys.stderr)

    return result


def _dry_run_plan(args: argparse.Namespace, out_dir: Path, size: str) -> PackResult:
    if args.image:
        anchor_desc, generated = args.image, False
    else:
        anchor_desc, generated = Path(out_dir / "character-sheet.png"), True
    print(f"dry-run · out_dir={out_dir} size={size} quality={args.quality} sheet={args.sheet}")
    print(f"anchor: {anchor_desc} ({'generated' if generated else 'from reference'})")
    for idx, expr in enumerate(args.expressions, start=1):
        suffix = f" text={expr.text!r}" if expr.text else ""
        print(f"  [{idx}] {expr.name} ({expr.emotion}){suffix}")
        print(f"      prompt: {expression_prompt(expr, breed=args.breed)}")
    return PackResult(out_dir=out_dir, anchor=Path(str(anchor_desc)), anchor_generated=generated)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_pack.GeneratePackTests -v`
Expected: PASS (2 tests; sheet test skips if Pillow missing).

- [ ] **Step 5: Commit**

```bash
git add skills/pet-image-skill/scripts/pack.py tests/test_pack.py
git commit -m "feat(pack): generate_pack orchestration with failure isolation and dry-run"
```

---

### Task 6: main() entry + CLI dry-run smoke

**Files:**
- Modify: `skills/pet-image-skill/scripts/pack.py`
- Modify: `tests/test_pack.py`

**Interfaces:**
- Produces: working `main(argv=None) -> int` that parses, runs, prints a summary, returns non-zero if any expression failed.

- [ ] **Step 1: Write the failing test**

Add to `tests/test_pack.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_pack.MainSmokeTests -v`
Expected: FAIL — `NotImplementedError` raised by the placeholder `main`, or non-zero exit.

- [ ] **Step 3: Write minimal implementation**

Replace the placeholder `main` in `pack.py` with:
```python
def main(argv: list[str] | None = None) -> int:
    args = parse_pack_args(argv)
    result = generate_pack(args)
    if args.dry_run:
        return 0
    print(f"pack → {result.out_dir}")
    anchor_kind = "generated" if result.anchor_generated else "from reference"
    print(f"anchor: {result.anchor} ({anchor_kind})")
    for path in result.written:
        print(f"  ✓ {path}")
    for failure in result.failed:
        print(f"  ✗ {failure}", file=sys.stderr)
    if result.sheet:
        print(f"contact sheet: {result.sheet}")
    return 1 if result.failed else 0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_pack -v`
Expected: PASS — all pack tests (parsing, prompt, anchor, sheet, generate, main smoke). Also re-run the full suite to confirm no regressions:
`python3 -m unittest discover -s tests -v` → all green (10 prior + new pack tests).

- [ ] **Step 5: Commit**

```bash
git add skills/pet-image-skill/scripts/pack.py tests/test_pack.py
git commit -m "feat(pack): wire main() entry with summary and dry-run smoke"
```

---

### Task 7: Skill-layer docs — emoji-pack.md + SKILL.md wiring

**Files:**
- Create: `skills/pet-image-skill/references/emoji-pack.md`
- Modify: `skills/pet-image-skill/SKILL.md`

No unit test (documentation). Verify via `npm run validate` (must stay 30/30).

- [ ] **Step 1: Create `references/emoji-pack.md`**

```markdown
# Emoji Pack (表情包)

Load this when the user wants a **set of chat stickers / 表情包** of one pet — the same character showing several emotions (e.g. 开心/生气/委屈/困/震惊/调皮), usually with short Chinese captions. This differs from the single `sticker` preset (one die-cut sticker).

## When to use
- "给我家猫做一套表情包", "表情包九宫格", "chat stickers of my dog", a pack of reactions.
- You want **consistency across multiple images** of the same pet.

## Identity & consistency (most important)
Both paths converge on **one anchor image referenced by every expression** — consistency comes from the anchor, not from re-rolling.
- **Has a pet photo** → use it as the anchor.
- **No photo** → first generate a **character sheet (定妆照)**: a neutral, front-facing, clean-background reference, then use *that* as the anchor.

## Default expression set
| # | name | mood | face/body |
|---|---|---|---|
| 1 | 开心 | happy | beaming smile, squinted happy eyes |
| 2 | 生气 | angry | furrowed brow, puffed cheeks, pout |
| 3 | 委屈 | wronged | teary puppy eyes, pouty lip |
| 4 | 困 | sleepy | droopy eyes, "Z", nodding off |
| 5 | 震惊 | shocked | wide eyes, open mouth, frozen |
| 6 | 调皮 | smug | wink, smirk, cheeky pose |

Customize with `--expressions "开心,摸鱼,震惊"` (unknown names get a generic expression).

## Chinese text
GPT Image 2 renders Chinese unreliably. Keep captions **short, large, bold, high-contrast**. If a caption comes out garbled, **re-roll just that one expression** (pack.py isolates failures).

## Anatomy guard
Every prompt carries: correct limb/paw count, no extra or fused digits, no warped face, clean silhouette — chibi sticker proportions.

## CLI (Mode A)
```bash
# from a reference photo
python3 skills/pet-image-skill/scripts/pack.py \
  -i my-pet.png --expressions "开心,生气,委屈,困,震惊,调皮" -o ./my-pack/

# no photo → generate a character sheet first
python3 skills/pet-image-skill/scripts/pack.py \
  --breed "Shiba Inu" --markers "red-sesame coat, white bib, curled tail" -o ./shiba-pack/
```
- `--no-sheet` skips the contact sheet (needs Pillow: `pip install pillow`).
- `--dry-run` prints the plan without calling the API.
- A single failed expression does not abort the pack; the summary lists successes and failures.

## Modes B / C (no local key)
Use the recipe above to write the per-expression prompts yourself and hand them to the host image tool (Mode B), or output the structured prompts for the user to run elsewhere (Mode C). Anchor identity by referencing the same photo / character sheet in every prompt.
```

- [ ] **Step 2: Wire into `SKILL.md`**

In `SKILL.md`, edit the **step 1 Classify** line to add `emoji-pack`:
```
1. **Classify request**: `generate`, `reference edit`, `inpaint`, `multi-reference`, or `emoji-pack`; identify species, breed, preset (...), composition, size, quality, and reference images.
```
In the **Reference loading** list, add a bullet:
```
- `references/emoji-pack.md`: chat-sticker packs (one character × N expressions); load for 表情包 requests.
```

- [ ] **Step 3: Verify**

Run: `npm run validate`
Expected: `✓ 全部 30 条 prompt 校验通过` (emoji-pack.md is not a `no*.md` template, so it is ignored by the validator — still 30).

- [ ] **Step 4: Commit**

```bash
git add skills/pet-image-skill/references/emoji-pack.md skills/pet-image-skill/SKILL.md
git commit -m "docs(pack): emoji-pack workflow + SKILL.md wiring"
```

---

### Task 8: npm script + final verification

**Files:**
- Modify: `package.json`

- [ ] **Step 1: Add npm script**

In `package.json` `scripts`, add after `"launcher:help"`:
```json
    "pack:dry-run": "python3 skills/pet-image-skill/scripts/pack.py --dry-run --breed \"Shiba Inu\" --expressions \"开心,生气\"",
```

- [ ] **Step 2: Verify the full surface**

Run each and confirm green:
```bash
python3 -m unittest discover -s tests -v          # all tests (cli + pack)
npm run validate                                   # 30/30 prompts
npm run validate:examples                          # 30/30 example images
python3 skills/pet-image-skill/scripts/pack.py --help
npm run pack:dry-run                               # prints a plan, exit 0
npm pack --dry-run                                 # tarball builds (pack.py ships under skills/)
```
Expected: tests OK; validators ✓; `pack.py --help` prints usage; `pack:dry-run` prints the anchor + 2 expression prompts; `npm pack` still builds.

- [ ] **Step 3: Commit**

```bash
git add package.json
git commit -m "chore(pack): add pack:dry-run npm script"
```

---

## Self-Review (completed during planning)

- **Spec coverage:** §1 overview → Tasks 1–6; §2 goals (N expressions, two identity paths, sheet, cli.py unchanged) → Tasks 1–6; §3 non-goals (no PIL text, no labels, no cli refactor) → honored; §4 architecture → file structure + bootstrap parity; §5 components → Tasks 1–6 each; §6 data flow → generate_pack; §7 error handling → per-expression try/except + PIL skip + anchor-abort; §8 recipe → DEFAULT_EXPRESSIONS; §9 tests → test_pack.py covers each unit + failure isolation + dry-run; §10 skill docs → Task 7; §11 file checklist → all files present. No gaps.
- **Placeholder scan:** none — every code step contains real code.
- **Type consistency:** `Expression`, `AnchorResult`, `PackResult`, `expression_prompt(expr, breed=None)`, `resolve_anchor(args, out_dir)`, `compose_sheet(images, out, cols, tile, gap)`, `generate_pack(args)`, `_ns(**overrides)`, `parse_pack_args` attribute names (`output_format`, `expressions`, `sheet`, `out_dir`) are used consistently across tasks and tests.

## Execution Handoff

Plan saved to `docs/superpowers/plans/2026-06-19-pet-emoji-pack.md`.
