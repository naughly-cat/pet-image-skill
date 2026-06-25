#!/usr/bin/env python3
"""CLI for pet-focused GPT Image generation and reference-image editing."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any


DEFAULT_MODEL = "gpt-image-2"
DEFAULT_QUALITY = "high"
DEFAULT_FORMAT = "png"
MAX_REFERENCE_IMAGE_BYTES = 50 * 1024 * 1024
MIN_IMAGE_PIXELS = 655_360
MAX_IMAGE_PIXELS = 8_294_400

SIZE_SHORTCUTS = {
    "1k": "1024x1024",
    "2k": "2048x2048",
    "4k": "3840x2160",
    "square": "1024x1024",
    "portrait": "1024x1536",
    "landscape": "1536x1024",
    "wide": "2048x1152",
    "tall": "2160x3840",
}

PRESET_SIZE = {
    "avatar": "portrait",
    "portrait": "portrait",
    "sticker": "square",
    "wallpaper": "tall",
    "memorial": "portrait",
    "card": "portrait",
    "social": "square",
}

PRESET_INSTRUCTIONS = {
    "avatar": (
        "Create a polished close-up pet avatar with a clear face silhouette, expressive eyes, "
        "clean background, flattering soft light, and breed-accurate features."
    ),
    "portrait": (
        "Create a refined pet portrait with natural anatomy, detailed fur or feather texture, "
        "gentle catchlights, and a premium editorial finish."
    ),
    "sticker": (
        "Create a cute die-cut sticker design with a readable silhouette, crisp edge, simple "
        "pose, playful expression, and minimal background clutter."
    ),
    "wallpaper": (
        "Create a high-resolution pet wallpaper with strong composition, generous negative "
        "space for icons, cinematic lighting, and detailed but calm background atmosphere."
    ),
    "memorial": (
        "Create a warm memorial pet portrait that feels peaceful, respectful, and comforting, "
        "with soft light, dignified expression, and no sad or disturbing imagery."
    ),
    "card": (
        "Create a pet greeting-card image with a clear focal pet, warm seasonal mood, balanced "
        "layout, and space for optional short text."
    ),
    "social": (
        "Create a social-media-ready pet image with an instantly readable subject, engaging "
        "expression, clean color palette, and strong square composition."
    ),
}


def slugify(text: str, max_len: int = 36) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower()).strip()
    slug = re.sub(r"[-\s]+", "-", slug)[:max_len].strip("-")
    return slug or "pet-image"


def resolve_size(value: str | None, preset: str | None) -> str:
    selected = value or PRESET_SIZE.get(preset or "", "square")
    return SIZE_SHORTCUTS.get(selected.lower(), selected)


def validate_resolved_size(value: str) -> tuple[int, int]:
    """Validate a concrete GPT Image 2 ``WIDTHxHEIGHT`` size."""
    size_match = re.fullmatch(r"(\d+)x(\d+)", value)
    if not size_match:
        raise ValueError("expected a size shortcut or a WxH literal")
    width, height = (int(part) for part in size_match.groups())
    long_edge, short_edge = max(width, height), min(width, height)
    pixels = width * height
    if long_edge > 3840:
        raise ValueError("maximum edge is 3840 pixels")
    if width % 16 or height % 16:
        raise ValueError("both edges must be multiples of 16 pixels")
    if short_edge == 0 or long_edge / short_edge > 3:
        raise ValueError("long edge to short edge ratio must not exceed 3:1")
    if not MIN_IMAGE_PIXELS <= pixels <= MAX_IMAGE_PIXELS:
        raise ValueError(
            f"total pixels must be between {MIN_IMAGE_PIXELS:,} and "
            f"{MAX_IMAGE_PIXELS:,}"
        )
    return width, height


def validate_input_image(
    path: Path, max_bytes: int = MAX_REFERENCE_IMAGE_BYTES
) -> str:
    """Validate a local PNG, JPEG, or WebP before it can be uploaded."""
    if not path.is_file():
        raise ValueError(f"not found: {path}")
    suffix = path.suffix.lower()
    expected = {
        ".png": "png",
        ".jpg": "jpeg",
        ".jpeg": "jpeg",
        ".webp": "webp",
    }.get(suffix)
    if expected is None:
        raise ValueError(
            f"unsupported image format {suffix or '(none)'}: use PNG, JPEG, or WebP"
        )
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"image is larger than {max_bytes // (1024 * 1024)} MiB: {path}")
    with path.open("rb") as handle:
        header = handle.read(12)
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        detected = "png"
    elif header.startswith(b"\xff\xd8\xff"):
        detected = "jpeg"
    elif len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        detected = "webp"
    else:
        detected = "unknown"
    if detected != expected:
        raise ValueError(
            f"image content does not match its {suffix} extension: {path}"
        )
    return detected


def default_output_path(prompt: str, extension: str) -> Path:
    stamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    return Path.cwd() / "pet-image-output" / f"{stamp}-{slugify(prompt)}.{extension}"


def load_env_chain() -> None:
    try:
        from dotenv import load_dotenv
    except ModuleNotFoundError:
        return
    load_dotenv(Path.cwd() / ".env", override=False)
    load_dotenv(Path.home() / ".env", override=False)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pet-image",
        description="Generate or edit pet images with breed-aware presets.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-p", "--prompt", required=True, help="Prompt or edit instruction.")
    parser.add_argument("-f", "--file", help="Output path. Defaults to ./pet-image-output/<timestamp>-<slug>.<format>.")
    parser.add_argument("-i", "--image", action="append", type=Path, default=[], help="Reference pet image. Repeat for multiple references.")
    parser.add_argument("-m", "--mask", type=Path, help="Alpha PNG mask for inpainting. Requires --image.")
    parser.add_argument("--preset", choices=sorted(PRESET_INSTRUCTIONS), help="Pet workflow preset.")
    parser.add_argument("--breed", help="Pet breed or species marker to preserve.")
    parser.add_argument("--pet-name", help="Optional pet name to mention in the prompt.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Image model. Default: {DEFAULT_MODEL}.")
    parser.add_argument("--size", help="Size literal or shortcut: square, portrait, landscape, tall, wide, 1k, 2k, 4k.")
    parser.add_argument("--quality", default=DEFAULT_QUALITY, choices=["auto", "low", "medium", "high"], help="Quality/cost dial.")
    parser.add_argument("-n", "--n", type=int, default=1, help="Number of images.")
    parser.add_argument("--format", dest="output_format", default=DEFAULT_FORMAT, choices=["png", "jpeg", "webp"], help="Output encoding.")
    parser.add_argument("--compression", dest="output_compression", type=int, help="0-100 compression for jpeg/webp.")
    parser.add_argument("--background", choices=["auto", "opaque"], help="Background hint forwarded to the API.")
    parser.add_argument("--moderation", choices=["auto", "low"], default="low", help="Generation moderation setting.")
    parser.add_argument("--user", help="Optional end-user identifier.")
    parser.add_argument("--dry-run", action="store_true", help="Print the resolved request JSON without calling the API.")
    return parser.parse_args(argv)


def validate_args(args: argparse.Namespace) -> int:
    if args.mask and not args.image:
        print("error: --mask requires at least one --image", file=sys.stderr)
        return 2
    for image_path in args.image:
        try:
            validate_input_image(image_path)
        except ValueError as exc:
            print(f"error: --image {exc}", file=sys.stderr)
            return 2
    if args.mask and not args.mask.is_file():
        print(f"error: --mask not found: {args.mask}", file=sys.stderr)
        return 2
    if args.output_compression is not None and not 0 <= args.output_compression <= 100:
        print("error: --compression must be between 0 and 100", file=sys.stderr)
        return 2
    if args.n < 1:
        print("error: --n must be at least 1", file=sys.stderr)
        return 2
    resolved_size = resolve_size(args.size, args.preset)
    try:
        validate_resolved_size(resolved_size)
    except ValueError as exc:
        print(
            f"error: invalid --size {args.size!r}: expected a shortcut "
            "(square/portrait/landscape/tall/wide/1k/2k/4k) or a valid WxH "
            f"literal like 1024x1024 ({exc})",
            file=sys.stderr,
        )
        return 2
    return 0


def build_prompt(args: argparse.Namespace) -> str:
    parts: list[str] = []
    if args.preset:
        parts.append(PRESET_INSTRUCTIONS[args.preset])
    if args.breed:
        parts.append(f"The pet is a {args.breed}; preserve the breed's signature body shape, coat pattern, ears, eyes, and proportions.")
    if args.pet_name:
        parts.append(f"The pet's name is {args.pet_name}; keep the result affectionate and personal without adding text unless requested.")
    if args.image:
        parts.append(
            "Use the reference image(s) as the primary identity source; preserve the pet's identity, markings, face shape, coat colors, proportions, and expression while changing only the requested style or scene."
        )
    parts.append(args.prompt.strip())
    parts.append("Keep the animal anatomically correct with natural limbs, paws or claws, eyes, and facial structure; avoid deformed faces, extra limbs, or mutant anatomy.")
    return " ".join(part for part in parts if part)


def resolved_request(args: argparse.Namespace) -> dict[str, Any]:
    endpoint = "edits" if args.image else "generations"
    size = resolve_size(args.size, args.preset)
    extension = args.output_format or DEFAULT_FORMAT
    output = Path(args.file) if args.file else default_output_path(args.prompt, extension)
    payload: dict[str, Any] = {
        "endpoint": endpoint,
        "model": args.model,
        "preset": args.preset or "",
        "prompt": build_prompt(args),
        "size": size,
        "quality": args.quality,
        "n": args.n,
        "output": str(output),
        "format": extension,
        "images": [str(p) for p in args.image],
        "mask": str(args.mask) if args.mask else "",
    }
    optional = {
        "background": args.background,
        "moderation": args.moderation if endpoint == "generations" else None,
        "compression": args.output_compression,
        "user": args.user,
    }
    payload.update({k: v for k, v in optional.items() if v is not None})
    return payload


def filter_none(values: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in values.items() if v is not None}


def call_api(args: argparse.Namespace, request: dict[str, Any]) -> Any:
    load_env_chain()
    if not os.environ.get("OPENAI_API_KEY"):
        print(
            "error: OPENAI_API_KEY is not set. Use --dry-run to inspect the request, or export OPENAI_API_KEY to render.",
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        from openai import OpenAI
    except ModuleNotFoundError:
        print("error: missing dependency 'openai'. Install with: pip install -e .", file=sys.stderr)
        sys.exit(2)

    client = OpenAI()
    if request["endpoint"] == "generations":
        return client.images.generate(**filter_none({
            "model": args.model,
            "prompt": request["prompt"],
            "size": request["size"],
            "quality": args.quality,
            "n": args.n,
            "background": args.background,
            "moderation": args.moderation,
            "output_format": args.output_format,
            "output_compression": args.output_compression,
            "user": args.user,
        }))

    image_handles = [p.open("rb") for p in args.image]
    mask_handle = args.mask.open("rb") if args.mask else None
    try:
        return client.images.edit(**filter_none({
            "model": args.model,
            "image": image_handles,
            "mask": mask_handle,
            "prompt": request["prompt"],
            "size": request["size"],
            "quality": args.quality,
            "n": args.n,
            "background": args.background,
            "output_format": args.output_format,
            "output_compression": args.output_compression,
            "user": args.user,
        }))
    finally:
        for handle in image_handles:
            handle.close()
        if mask_handle:
            mask_handle.close()


def unique_path(path: Path) -> Path:
    """Return ``path`` or ``path-1``/``path-2``/… if it already exists.

    Two rapid re-renders or a batch collision must never silently destroy a
    previous result, so every write resolves to a non-existing filename.
    """
    if not path.exists():
        return path
    stem, suffix = path.stem, path.suffix
    counter = 1
    while True:
        candidate = path.with_name(f"{stem}-{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


MAX_DOWNLOAD_BYTES = 25 * 1024 * 1024


def download_image(url: str, max_bytes: int = MAX_DOWNLOAD_BYTES) -> bytes:
    """Download an API-returned image URL safely.

    The URL originates from the response body, so a malicious or misconfigured
    OpenAI-compatible endpoint could point at ``file://`` (local file read) or an
    internal host (SSRF). Require https and stream with a hard byte cap rather
    than an unbounded in-memory ``read()``.
    """
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() != "https":
        raise ValueError(
            f"refusing non-https image URL scheme {parsed.scheme or '(none)'}: {url}"
        )
    chunks: list[bytes] = []
    total = 0
    # The URL scheme is restricted to HTTPS above.
    with urllib.request.urlopen(url, timeout=300) as response:  # nosec B310
        while True:
            chunk = response.read(65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError(f"image URL exceeded {max_bytes} byte cap")
            chunks.append(chunk)
    return b"".join(chunks)


def write_outputs(data: list[Any], out_path: Path, n: int) -> list[Path]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for idx, item in enumerate(data):
        b64 = getattr(item, "b64_json", None)
        url = getattr(item, "url", None)
        if b64:
            raw = base64.b64decode(b64)
        elif url:
            raw = download_image(url)
        else:
            print(f"error: response item {idx} has neither b64_json nor url", file=sys.stderr)
            sys.exit(1)

        if n == 1:
            target = out_path
        else:
            # First image lands at the bare -f path; later images get a suffix.
            suffix = "" if idx == 0 else f"_{idx}"
            target = out_path.with_name(f"{out_path.stem}{suffix}{out_path.suffix}")
        # Never silently clobber a previous render.
        target = unique_path(target)
        target.write_bytes(raw)
        written.append(target)
    return written


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    validation_code = validate_args(args)
    if validation_code:
        return validation_code

    request = resolved_request(args)
    if args.dry_run:
        print(json.dumps(request, indent=2, ensure_ascii=False))
        return 0

    try:
        response = call_api(args, request)
    except Exception as exc:  # API SDK exceptions vary across versions.
        print(f"error: image request failed: {exc}", file=sys.stderr)
        return 1

    data = getattr(response, "data", None) or []
    if not data:
        print("error: API returned no images", file=sys.stderr)
        return 1

    try:
        written = write_outputs(data, Path(request["output"]), args.n)
    except Exception as exc:
        print(f"error: failed to write output: {exc}", file=sys.stderr)
        return 1

    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
