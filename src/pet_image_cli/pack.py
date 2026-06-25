#!/usr/bin/env python3
"""Installable emoji-pack (表情包) generator for pet-image-skill.

Produces N expressions of one consistent pet character as individual square
images plus an optional contact sheet. Identity consistency comes from a
single anchor image referenced by every expression edit. Reuses
pet_image_cli.cli for the actual API/IO; this module only orchestrates.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from importlib import resources as importlib_resources
from pathlib import Path
from typing import Any
from pet_image_cli import cli as pet_cli  # noqa: E402


MAX_EXPRESSIONS = 16
MAX_REFERENCE_IMAGE_BYTES = pet_cli.MAX_REFERENCE_IMAGE_BYTES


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


# ---------------------------------------------------------------------------
# Emoji library + template data loading
#
# The authoritative source lives in skills/pet-image-skill/references/
# (emoji-library.md, emoji-templates.md). A mirror ships inside the installed
# package at pet_image_cli/data/*.json (kept in sync by sync-emoji-data.js) so
# pack.py works regardless of the working directory. Resolution order:
#   1. --data-dir / --data-file override (debugging / private templates)
#   2. references/*.md walked up from cwd (source checkouts / skill folders)
#   3. packaged JSON mirror (pip/uvx installs)
#   4. nothing found -> graceful degradation (only the bundled defaults work)
# ---------------------------------------------------------------------------

_LIBRARY_FILE = "emoji-library"
_TEMPLATES_FILE = "emoji-templates"

_JSON_BLOCK_RE = re.compile(r"```json\r?\n([\s\S]*?)\r?\n```")


def _normalize_data_dir(data_dir: Path | str | None) -> Path | None:
    if data_dir is None:
        return None
    resolved = Path(data_dir).expanduser().resolve()
    if not resolved.is_dir():
        raise ValueError(f"emoji data directory not found: {resolved}")
    return resolved


def _iter_data_candidates(stem: str, data_dir: Path | str | None = None) -> list[Any]:
    """Yield candidate data paths for ``stem`` in resolution order."""
    override = _normalize_data_dir(data_dir)
    if override is not None:
        candidates = [
            candidate
            for candidate in (override / f"{stem}.json", override / f"{stem}.md")
            if candidate.is_file()
        ]
        if not candidates:
            raise ValueError(
                f"emoji data directory {override} must contain {stem}.json or {stem}.md"
            )
        return candidates

    candidates: list[Any] = []
    # walk up from cwd looking for the references/*.md source of truth
    here = Path.cwd()
    seen_paths: set[Path] = set()
    for ancestor in [here, *here.parents]:
        for candidate in (
            ancestor / "skills" / "pet-image-skill" / "references" / f"{stem}.md",
            ancestor / "references" / f"{stem}.md",
        ):
            if candidate.is_file():
                resolved = candidate.resolve()
                if resolved not in seen_paths:
                    candidates.append(candidate)
                    seen_paths.add(resolved)

    # packaged mirror (works from any cwd once installed)
    try:
        ref = importlib_resources.files("pet_image_cli").joinpath("data", f"{stem}.json")
        if ref.is_file():
            candidates.append(ref)
    except (ModuleNotFoundError, FileNotFoundError, AttributeError):
        pass
    return candidates


def _candidate_suffix(candidate: Any) -> str:
    return Path(getattr(candidate, "name", str(candidate))).suffix


def _extract_json_block(markdown: str, label: str) -> str:
    match = _JSON_BLOCK_RE.search(markdown)
    if not match:
        raise ValueError(f"{label}: no ```json``` block found")
    return match.group(1)


def _load_data_file(stem: str, data_dir: Path | str | None = None) -> Any | None:
    """Return parsed JSON for ``stem`` (library/templates), or None if unavailable."""
    for candidate in _iter_data_candidates(stem, data_dir=data_dir):
        label = str(candidate)
        try:
            raw = candidate.read_text(encoding="utf-8")
        except OSError as exc:
            raise ValueError(f"{label}: could not read emoji data: {exc}") from exc
        if _candidate_suffix(candidate) == ".md":
            raw = _extract_json_block(raw, label)
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{label}: invalid JSON: {exc}") from exc
    return None


@dataclass(frozen=True)
class Template:
    id: str
    name: str
    description: str
    expressions: list[str]


def load_emoji_library(data_dir: Path | str | None = None) -> list[Expression]:
    """Load curated expressions from the emoji library data file (may be empty)."""
    data = _load_data_file(_LIBRARY_FILE, data_dir=data_dir) or {}
    expressions = data.get("expressions", [])
    if not isinstance(expressions, list):
        raise ValueError("emoji-library expressions must be a list")
    out: list[Expression] = []
    for idx, item in enumerate(expressions):
        if not isinstance(item, dict):
            raise ValueError(f"emoji-library expressions[{idx}] must be an object")
        missing = [key for key in ("name", "emotion", "face") if key not in item]
        if missing:
            raise ValueError(
                f"emoji-library expressions[{idx}] missing {', '.join(missing)}"
            )
        text = item.get("text", "")
        if text is None:
            text = ""
        values = (item["name"], item["emotion"], item["face"], text)
        if not all(isinstance(value, str) for value in values):
            raise ValueError(
                f"emoji-library expressions[{idx}] fields must be strings"
            )
        if (
            not item["name"].strip()
            or not item["emotion"].strip()
            or not item["face"].strip()
        ):
            raise ValueError(
                f"emoji-library expressions[{idx}] name/emotion/face must be non-empty"
            )
        out.append(Expression(
            name=item["name"],
            emotion=item["emotion"],
            face=item["face"],
            text=text,
        ))
    return out


def load_templates(data_dir: Path | str | None = None) -> list[Template]:
    """Load themed template presets from the templates data file (may be empty)."""
    data = _load_data_file(_TEMPLATES_FILE, data_dir=data_dir) or {}
    templates = data.get("templates", [])
    if not isinstance(templates, list):
        raise ValueError("emoji-templates templates must be a list")
    out: list[Template] = []
    for idx, item in enumerate(templates):
        if not isinstance(item, dict):
            raise ValueError(f"emoji-templates templates[{idx}] must be an object")
        missing = [
            key for key in ("id", "name", "description", "expressions")
            if key not in item
        ]
        if missing:
            raise ValueError(
                f"emoji-templates templates[{idx}] missing {', '.join(missing)}"
            )
        if not all(
            isinstance(item[key], str)
            for key in ("id", "name", "description")
        ):
            raise ValueError(
                f"emoji-templates templates[{idx}] id/name/description must be strings"
            )
        if not isinstance(item["expressions"], list):
            raise ValueError(
                f"emoji-templates templates[{idx}] expressions must be a list"
            )
        expressions = item["expressions"]
        if not all(isinstance(name, str) for name in expressions):
            raise ValueError(
                f"emoji-templates templates[{idx}] expressions must contain strings"
            )
        out.append(Template(
            id=item["id"],
            name=item["name"],
            description=item["description"],
            expressions=expressions,
        ))
    return out


def _library_by_name(data_dir: Path | str | None = None) -> dict[str, Expression]:
    library: dict[str, Expression] = {}
    for expression in load_emoji_library(data_dir=data_dir):
        if expression.name in library:
            raise ValueError(f"duplicate emoji expression name: {expression.name}")
        library[expression.name] = expression
    return library


def resolve_template(
    template_id_or_name: str,
    data_dir: Path | str | None = None,
) -> list[Expression]:
    """Resolve a template id/name to its full Expression list, joined via the library."""
    templates = load_templates(data_dir=data_dir)
    key = template_id_or_name.strip()
    folded = key.casefold()
    match = None
    for t in templates:
        if (
            t.id == key
            or t.name == key
            or t.id.casefold() == folded
            or t.name.casefold() == folded
        ):
            match = t
            break
    if match is None:
        available = ", ".join(f"{t.id} ({t.name})" for t in templates) or "(none)"
        raise ValueError(
            f"unknown template {template_id_or_name!r}; available: {available}"
        )
    return resolve_expressions(match.expressions, data_dir=data_dir)


def parse_expression_names(text: str | None) -> list[str]:
    if not text:
        return [e.name for e in DEFAULT_EXPRESSIONS]
    return [n.strip() for n in text.split(",") if n.strip()]


def resolve_expressions(
    names: list[str],
    data_dir: Path | str | None = None,
) -> list[Expression]:
    out: list[Expression] = []
    library = _library_by_name(data_dir=data_dir)
    for n in names:
        if n in library:
            out.append(library[n])                       # 1. curated library recipe
        elif n in _BY_NAME:
            out.append(_BY_NAME[n])                       # 2. bundled code defaults
        else:
            out.append(Expression(n, n, f"a clear {n} expression, expressive face and body language"))  # 3. generic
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
    parser.add_argument(
        "--template",
        help="A themed preset id or name (e.g. office-worker / 职场打工人). "
             "Mutually exclusive with --expressions.",
    )
    parser.add_argument(
        "--list-templates",
        action="store_true",
        help="List the available themed presets and exit (no API call).",
    )
    parser.add_argument(
        "--data-dir", "--data-file",
        dest="data_file",
        metavar="DATA_DIR",
        type=Path,
        help="Directory containing emoji-library.json / emoji-templates.json to override the bundled data.",
    )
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

    if args.list_templates:
        args.expressions = []
        return args

    if args.template and args.expressions:
        parser.error("--template and --expressions are mutually exclusive")

    if args.template:
        # Resolve immediately when the template is known so callers can read
        # args.expressions right after parsing; unknown templates are deferred
        # to validate_pack_args so the error is a clean ValueError (exit 2).
        try:
            args.expressions = resolve_template(args.template, data_dir=args.data_file)
        except ValueError as exc:
            if not str(exc).startswith("unknown template "):
                raise
            args.expressions = []
    else:
        args.expressions = resolve_expressions(
            parse_expression_names(args.expressions),
            data_dir=args.data_file,
        )
    return args


def safe_filename_slug(value: str, max_len: int = 48) -> str:
    """Return a bounded Unicode filename component without path syntax."""
    cleaned = re.sub(r"[^\w-]+", "-", value, flags=re.UNICODE)
    return cleaned.strip("-_")[:max_len] or "expression"


def ensure_within_directory(path: Path, directory: Path) -> Path:
    """Resolve ``path`` and reject writes outside ``directory``."""
    resolved_directory = directory.resolve()
    resolved_path = path.resolve()
    try:
        resolved_path.relative_to(resolved_directory)
    except ValueError as exc:
        raise ValueError(
            f"output path is outside output directory: {resolved_path}"
        ) from exc
    return resolved_path


def validate_pack_args(args: argparse.Namespace) -> str:
    """Validate a pack request and return its concrete square size."""
    if getattr(args, "list_templates", False):
        raise ValueError("--list-templates prints and exits; nothing to validate")
    breed = (args.breed or "").strip()
    if args.image is None and not breed:
        raise ValueError("provide --image or --breed as the pet identity source")
    if args.image is not None:
        pet_cli.validate_input_image(args.image, MAX_REFERENCE_IMAGE_BYTES)
    # An unknown template leaves args.expressions empty; surface the available list.
    template = getattr(args, "template", None)
    if template and not args.expressions:
        # Re-resolve to raise the informative "available: ..." error.
        resolve_template(template, data_dir=getattr(args, "data_file", None))
    count = len(args.expressions)
    if count < 1:
        raise ValueError("provide at least one expression")
    if count > MAX_EXPRESSIONS:
        raise ValueError(f"a pack supports at most {MAX_EXPRESSIONS} expressions")
    size = pet_cli.resolve_size(args.size, None)
    width, height = pet_cli.validate_resolved_size(size)
    if width != height:
        raise ValueError("emoji-pack images must use a square size")
    return size


IDENTITY_CLAUSE = (
    "Use the reference image as the identity anchor; preserve the pet's markings, "
    "face shape, coat colors, ear shape, eye color, body proportions, and recognizable "
    "look while changing only the requested expression, pose, and caption."
)
STYLE_CLAUSE = (
    "one character only in a cute chibi reaction-image style, big expressive head, "
    "simple flat background, bold clean outlines, centered square composition, safe "
    "margins around the character, no cropping."
)
ANATOMY_GUARD = (
    "correct number of limbs and paws, no extra or fused digits, no warped facial "
    "features, no duplicate animals, clean readable silhouette."
)
TEXT_GUIDE = "short Chinese caption, large bold clear characters, high contrast, fully legible"


def expression_prompt(expr: Expression, breed: str | None = None) -> str:
    article = "an" if expr.emotion[:1].lower() in "aeiou" else "a"
    parts: list[str] = [
        f"The pet shows {article} {expr.emotion} ({expr.name}) mood: {expr.face}."
    ]
    if breed:
        parts.append(f"The pet is a {breed}; keep its breed-accurate features.")
    parts.append(IDENTITY_CLAUSE)
    parts.append(STYLE_CLAUSE)
    if expr.text:
        parts.append(f'Include the Chinese text "{expr.text}" as a {TEXT_GUIDE}.')
    parts.append(ANATOMY_GUARD)
    return " ".join(parts)


@dataclass(frozen=True)
class AnchorResult:
    path: Path
    generated: bool


def character_sheet_prompt(breed: str | None, markers: str | None) -> str:
    subject = f"a {breed}" if breed else "a pet"
    marker_clause = f" Signature features: {markers}." if markers else ""
    return (
        f"Neutral full-body character sheet (定妆照) of {subject}, one pet only, "
        f"front-facing and fully visible from ears to paws and tail, centered with a calm "
        f"neutral expression, clean plain white background, even soft studio lighting."
        f"{marker_clause} This image is an identity reference, so capture the pet's exact "
        "markings, coat colors, eye color, ear shape, tail, limbs, and proportions clearly. "
        "Anatomically correct, no cropped body parts, no duplicate animal."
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
    out_path = ensure_within_directory(
        out_dir / f"character-sheet.{args.output_format}", out_dir
    )
    response = pet_cli.call_api(api_args, request)
    data = getattr(response, "data", None) or []
    if not data:
        raise RuntimeError("API returned no anchor image")
    written = pet_cli.write_outputs(data, out_path, 1)
    if not written:
        raise RuntimeError("failed to write generated anchor image")
    return AnchorResult(written[0], generated=True)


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
    try:
        for idx, img_path in enumerate(images):
            r, c = divmod(idx, cols)
            with Image.open(img_path) as source:
                tile_image = source.convert("RGB").resize((tile, tile))
            try:
                canvas.paste(tile_image, (gap + c * cell, gap + r * cell))
            finally:
                tile_image.close()
        out.parent.mkdir(parents=True, exist_ok=True)
        target = pet_cli.unique_path(out)
        canvas.save(target, format="PNG")
        return target
    finally:
        canvas.close()


@dataclass
class PackResult:
    out_dir: Path
    anchor: Path | None = None
    anchor_generated: bool = False
    written: list[Path] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    sheet: Path | None = None


def _default_out_dir() -> Path:
    stamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S-%f")
    return Path.cwd() / "pet-image-output" / f"emoji-pack-{stamp}"


def generate_pack(args: argparse.Namespace) -> PackResult:
    size = validate_pack_args(args)
    out_dir = (args.out_dir or _default_out_dir()).resolve()

    if args.dry_run:
        return _dry_run_plan(args, out_dir, size)

    out_dir.mkdir(parents=True, exist_ok=True)

    anchor = resolve_anchor(args, out_dir)
    result = PackResult(out_dir=out_dir, anchor=anchor.path, anchor_generated=anchor.generated)

    for idx, expr in enumerate(args.expressions, start=1):
        print(f"[{idx}/{len(args.expressions)}] {expr.name}", flush=True)
        slug = safe_filename_slug(expr.name)
        target = ensure_within_directory(
            out_dir / f"pack-{idx:02d}-{slug}.{args.output_format}", out_dir
        )
        target = pet_cli.unique_path(target)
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
        anchor_desc = Path(out_dir / f"character-sheet.{args.output_format}")
        generated = True
    print(f"dry-run · out_dir={out_dir} size={size} quality={args.quality} sheet={args.sheet}")
    print(f"anchor: {anchor_desc} ({'generated' if generated else 'from reference'})")
    for idx, expr in enumerate(args.expressions, start=1):
        suffix = f" text={expr.text!r}" if expr.text else ""
        print(f"  [{idx}] {expr.name} ({expr.emotion}){suffix}")
        print(f"      prompt: {expression_prompt(expr, breed=args.breed)}")
    return PackResult(out_dir=out_dir, anchor=Path(str(anchor_desc)), anchor_generated=generated)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_pack_args(argv)
        if args.list_templates:
            templates = load_templates(data_dir=args.data_file)
            if not templates:
                print("(no themed presets available; emoji data not found)", file=sys.stderr)
            for t in templates:
                print(f"{t.id}\t{t.name}\t{len(t.expressions)} expressions\t{t.description}")
            return 0
        result = generate_pack(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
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


if __name__ == "__main__":
    sys.exit(main())
