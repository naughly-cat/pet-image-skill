---
name: pet-image-skill
description: "Use when a user asks to generate or edit pet and animal images, including pet-photo transformations, breed-accurate portraits, avatars, stickers, wallpaper, memorial art, cards, social posts, inpainting, emoji pack sets, chat stickers, reaction stickers, 表情包, emoji pack templates, 表情包模板, cats, dogs, rabbits, birds, or exotic pets."
---

# pet-image-skill

Pet-vertical GPT Image 2 prompt gallery + runnable image CLIs. Gallery-first: search the bundled pet library before drafting, then render single images with `pet-image` or reaction packs with `pet-image-pack`. Fall back to the host image tool or prompt-only advice when no local renderer/key exists.

## Operating loop

1. **Classify request**: `generate`, `reference edit`, `inpaint`, `multi-reference`, or `emoji-pack`; identify species, breed, preset (`avatar`, `sticker`, `wallpaper`, `memorial`, `card`, `social`, `portrait`), composition, size, quality, and reference images.
2. **Search the pet gallery first**: open `references/gallery.md`, locate the matching species directory, then load the ONE closest `references/<species>/no<NN>-<slug>.md` template (2-3 only for hybrids).
3. **Refine with craft**: load `references/craft.md` and check breed markers against `references/pet-breeds.md`. Load `references/workflows.md` for pet-photo transformations, reference edits, inpainting, memorial art, stickers, or wallpapers. For `emoji-pack`, also load `references/emoji-pack.md`.
4. **Confer when useful**: for costly, ambiguous, or sentimental work, ask at most one concise question about breed, mood, text, or output use. Skip discussion for precise "generate now" requests.
5. **Preflight**: verify endpoint mode, size, quality, output path, and any `-i` / `-m` files. Never print API keys.
6. **Execute**:
   - Mode A, emoji pack: call `pet-image-pack` or `scripts/pack.py`.
   - Mode A, other image work: call `pet-image` or `scripts/generate.py`.
   - Mode B: if the host has a native image tool and the user prefers it, hand over the final prompt plus size/quality.
   - Mode C: output the structured JSON and assembled plain prompt; do not pretend an image was generated.
7. **Report**: output file path(s), mode, key flags, and one concise refinement suggestion if useful.

Fast path: precise request + "generate now" -> quick gallery/craft check -> CLI or host render. For 表情包, use one identity anchor for every expression and render through `pet-image-pack`; prefer `--template <id>` for themed packs (see `references/emoji-pack.md` § Template presets).

## CLI resolution

Preferred call order:

```bash
# Existing installed CLI
pet-image -p "PROMPT" [-f OUT] [-i REF...] [-m MASK] [options]

# Installed/copied skill folder
python3 "$SKILL_DIR/scripts/generate.py" -p "PROMPT" [-f OUT] [-i REF...] [-m MASK] [options]

# From this repo checkout
python3 skills/pet-image-skill/scripts/generate.py -p "PROMPT" [options]
```

`scripts/generate.py` resolves: repo-local `src/pet_image_cli` -> installed package -> `pet-image` executable -> transient `uvx` / `uv` fallback.

Emoji-pack resolution follows the same pattern:

```bash
# Existing installed CLI
pet-image-pack -i pet.png --expressions "开心,生气,委屈"

# Installed/copied skill folder
python3 "$SKILL_DIR/scripts/pack.py" -i pet.png --expressions "开心,生气,委屈"

# From this repo checkout
python3 skills/pet-image-skill/scripts/pack.py --breed "Shiba Inu" --dry-run
```

## Render modes

Probe with `scripts/check-mode.js [--json]` when unsure.

| Mode | When | What to do |
|---|---|---|
| **A · local-render** | `OPENAI_API_KEY` is set and local CLI/launcher is available | Call `pet-image` / `scripts/generate.py`, or `pet-image-pack` / `scripts/pack.py` for 表情包; API calls may bill the user's OpenAI account. |
| **B · host-delegate** | Host has a native image tool or user does not want local key use | Generate the final prompt, then hand it to the host image tool. |
| **C · advisor-only** | No key and no host image tool | Output structured JSON + assembled prompt only. |

## CLI flags

| Flag | Use |
|---|---|
| `-p, --prompt` | Required prompt or edit instruction |
| `-f, --file` | Output path; defaults to `./pet-image-output/<timestamp>-<slug>.<format>` |
| `-i, --image` | Reference pet image; repeat for multi-reference edits |
| `-m, --mask` | Alpha PNG mask for inpainting; requires `-i` |
| `--preset` | `avatar`, `portrait`, `sticker`, `wallpaper`, `memorial`, `card`, `social` |
| `--breed` | Breed/species marker to preserve |
| `--pet-name` | Optional pet name for personal prompts |
| `--size` | `square`, `portrait`, `landscape`, `tall`, `wide`, `1k`, `2k`, `4k`, or literal |
| `--quality` | `low`, `medium`, `high`, `auto` |
| `--format` | `png`, `jpeg`, `webp` |
| `--dry-run` | Print resolved request JSON without calling the API |

Examples:

```bash
pet-image -p "soft studio avatar" --preset avatar --breed "Shiba Inu" --pet-name "Mochi" -f mochi-avatar.png
pet-image -p "turn this pet into a cute die-cut sticker" -i my-pet.png --preset sticker -f sticker.png
pet-image -p "replace the background with a warm garden" -i my-pet.png -m background-mask.png --preset portrait
```

> The CLI takes a single pre-assembled prompt via `-p`. It does **not** parse the structured JSON templates — assemble the `craft.md` fields into one prompt string yourself, then pass it to `-p`. The CLI only layers on the `--preset` boilerplate, the `--breed`/`--pet-name` identity clauses, reference-image handling, and the anatomy guard.

## Size and quality policy

| Use | Default size | Quality |
|---|---|---|
| Avatar / portrait | `portrait` | `high` |
| Sticker | `square` | `medium` or `high` |
| Emoji pack / reaction stickers | `square`, `1k`, or `2k` | `high` |
| Phone wallpaper | `tall` | `high` |
| Social post | `square` | `medium-high` |
| Greeting card | `portrait` | `high` |
| Memorial art | `portrait` | `high` |

Use `--dry-run` before expensive or uncertain calls.

## Reference loading

- `references/gallery.md`: routing index. Load first.
- `references/<species>/no<NN>-<slug>.md`: concrete templates. Load the closest one.
- `references/craft.md`: breed accuracy, anatomy, lens/light, and JSON output contract.
- `references/pet-breeds.md`: breed marker verification.
- `references/workflows.md`: reference photo editing, avatars, stickers, wallpapers, memorial art, cards, and inpainting.
- `references/emoji-pack.md`: chat-sticker packs (one character × N expressions); load for 表情包 requests and run `scripts/pack.py`.

Load the smallest useful slice; never load every species file by default.
