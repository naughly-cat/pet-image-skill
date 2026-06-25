# Pet Emoji Pack (表情包) — Design Spec

- **Date:** 2026-06-19
- **Status:** Approved (brainstorming complete)
- **Branch:** `feature/emoji-pack` (based on `fix/review-p0-p1`)
- **Depends on:** the hardened `cli.py` from the P0/P1 fix branch (`download_image`, `write_outputs`, `unique_path`, size validation)

## 1. Overview

Extend `pet-image-skill` with a **表情包 (chat sticker / emoji pack) generator**: a set of N expressions of one consistent pet character, delivered as N individual square images **plus** one contact-sheet grid. Text is rendered directly by GPT Image 2 (Chinese). Identity consistency is achieved by referencing a single **anchor image** in every expression generation.

This is distinct from the existing single-image `sticker` preset, which produces one die-cut sticker.

## 2. Goals

- Generate a pack of N (default **6**) expressions of one consistent pet character.
- Support **two identity sources**: (a) a user reference photo, or (b) an auto-generated **character sheet** (定妆照) when no photo is given.
- Deliver **N individual square PNGs + one contact sheet** (grid composite).
- Keep `cli.py` unchanged; isolate pack logic in `scripts/pack.py`.
- Serve as agent-facing knowledge in **Mode B/C** (docs) and as a runnable tool in **Mode A** (`pack.py`).

## 3. Non-goals (YAGNI)

- **No PIL-based text overlay** — text is model-direct (user choice); pack.py does not render text.
- **No animated/sequential frames.**
- **No chat-app export** (e.g. WeChat sticker format) — future work.
- **No contact-sheet text labels** — the model bakes text into each tile, so the sheet needs none (also avoids a CJK-font dependency).
- **No refactor of `cli.py` into subcommands.**

## 4. Architecture (three layers)

| Layer | Files | Responsibility |
|---|---|---|
| **Skill (knowledge)** | `references/emoji-pack.md` (new), `SKILL.md` (edit) | When to use, default expression set, character-consistency phrasing, Chinese-text guidance, chibi anatomy guard, CLI shape. |
| **Runnable (Mode A)** | `scripts/pack.py` (new) | Orchestrate: resolve anchor → generate N expressions → composite contact sheet. Imports `pet_image_cli.cli` functions; does **not** duplicate API plumbing. |
| **CLI** | `cli.py`, `generate.py` (unchanged) | Single-image rendering stays focused; pack.py reuses its functions. |

`pack.py` is a peer entry to `generate.py`. PIL is imported lazily; if absent, the contact sheet is skipped with an install hint (N images still delivered).

## 5. Components (`scripts/pack.py`)

### 5.1 CLI surface
```
python3 skills/pet-image-skill/scripts/pack.py \
  -i my-pet.png \                                   # identity anchor (optional)
  --expressions "开心,生气,委屈,困,震惊,调皮" \        # default = these 6
  -o ./my-pack/ \                                   # default ./pet-image-output/emoji-pack-<ts>/
  --size square --quality high --sheet              # --sheet default on; --no-sheet to disable

# No -i → generate a character sheet first:
python3 skills/pet-image-skill/scripts/pack.py \
  --breed "Shiba Inu" --markers "red-sesame coat,white bib,curled tail" \
  --expressions "开心,生气,委屈,困,震惊,调皮" -o ./shiba-pack/
```

### 5.2 Functions
- `parse_pack_args(argv) -> Namespace` — `-i/--image`, `--breed`, `--markers`, `--expressions` (comma list; default `DEFAULT_EXPRESSIONS`), `-o/--out-dir`, `--size` (default `square`), `--quality` (default `high`), `--format`, `--sheet/--no-sheet`, `--dry-run`.
- `DEFAULT_EXPRESSIONS` — the 6-row recipe table (see §8); source of truth, mirrored in `emoji-pack.md`.
- `resolve_anchor(args) -> tuple[Path, bool]` — if `args.image`: return `(path, False)`. Else: build a 定妆照 prompt (neutral front-facing, clean background, breed+markers), call `cli.call_api`, write `character-sheet.png` into the out-dir, return `(that_path, True)`.
- `expression_prompt(anchor, expr, args) -> str` — assemble: identity-preservation clause (preserve markings/face/coat/proportions from the anchor) → expression (emotion/face/body) → sticker/chibi style (big head, simple background) → short large Chinese text if `expr.text` → anatomy guard ("chibi proportions, correct limb count, no extra digits, no warped face").
- `generate_pack(args) -> PackResult` — resolve anchor → for each expression: `cli.call_api` (edits endpoint, `image=anchor`) → `cli.write_outputs` to `pack-NN-<expr-slug>.png` → if `--sheet`: `compose_sheet` → return summary (files, anchor source, succeeded/failed).
- `compose_sheet(images: list[Path], out: Path, cols: int | None) -> Path` — PIL: load tiles, resize to a uniform square, lay out a grid (`cols = ceil(sqrt(N))` if unset), paste with a small gap, save `pack-contact-sheet.png`. No text labels.

### 5.3 Reused from `cli.py`
`call_api`, `write_outputs`, `download_image`, `unique_path`, size/preset resolution, and the `OPENAI_API_KEY` / openai-import guard. pack.py calls these directly (import, not subprocess).

## 6. Data flow & consistency strategy

```
pack.py
  → resolve_anchor  ──(no -i)──► generate character sheet via cli.call_api ──┐
  └──(has -i)───────────────────────────────────────────────────────────────┤
                                                                             ▼
                          anchor image  ──►  for each expression:
                              cli.call_api(endpoint=edits, image=anchor, prompt=expression_prompt(...))
                              cli.write_outputs → pack-NN-<expr>.png
                          compose_sheet(PIL) → pack-contact-sheet.png
                          report
```

**Both identity paths converge on one anchor image → N edits.** The model preserves identity from the same anchor every time (the existing reference-photo mechanism, applied N times). For the no-photo path, the auto-generated character sheet *becomes* that anchor. **Consistency comes from the anchor, not from luck.**

## 7. Error handling & robustness

- Reuse `cli` validations (size literal/shortcut, etc.).
- **Per-expression failure isolation:** if one expression's API call raises, log it and continue; the final report lists `N succeeded / M failed`. A 6-pack with 1 failure delivers 5 images + a clear list (no crash).
- **Anchor-generation failure** (no-photo path): if the character sheet can't be generated, abort with a clear message (no anchor ⇒ cannot proceed).
- **PIL missing:** skip the contact sheet, print `pip install pillow` hint, still deliver the N images. (PIL is an optional dependency.)
- **Mode discipline:** `pack.py` is Mode A (needs `OPENAI_API_KEY`). In Mode B/C the agent uses `emoji-pack.md` knowledge to hand prompts to the host tool / output structured prompts — `pack.py` is not used. Document this in `emoji-pack.md`.
- **Naming collisions:** each pack writes to a run sub-dir `./pet-image-output/emoji-pack-<ts>/`; files are `pack-NN-<expr-slug>.png` and reuse `cli.unique_path` for safety.

## 8. Default expression set (recipe)

English fragments work best for GPT Image 2; `name` is the Chinese label and slug source.

| # | name | emotion | face / body (prompt fragment) | text |
|---|---|---|---|---|
| 1 | 开心 | happy | beaming open-mouth smile, happy squinted eyes, joyful bounce | "" |
| 2 | 生气 | angry | furrowed brow, puffed cheeks, tiny angry puff, arms-crossed pout | "哼!" |
| 3 | 委屈 | wronged | big teary puppy eyes, pouty lip, head tilted down, slightly watery | "呜呜" |
| 4 | 困 | sleepy | half-closed droopy eyes, small "Z", slumped and nodding off | "困…" |
| 5 | 震惊 | shocked | wide round eyes, tiny open mouth, startled freeze | "?!" |
| 6 | 调皮 | smug | one-eyed wink, playful smirk, cheeky pose | "嘿嘿" |

Text guidance baked into every prompt that has text: **"short Chinese caption, large bold clear characters, high contrast, legible"** — and the doc note: if text comes out garbled, re-roll that single expression.

## 9. Testing (TDD — write failing test first, then implement)

`tests/test_pack.py`, monkeypatching `pet_image_cli.cli.call_api` (no real network):

- `expression_prompt` contains the identity-preservation clause, the expression's face/body markers, and the anatomy guard.
- `resolve_anchor`: with `-i` returns the path and `generated=False`; without `-i` calls (mocked) `call_api` and returns a generated path with `generated=True`.
- `compose_sheet`: given N tiny fixture PNGs, produces a grid image of the expected pixel size (skip the test if PIL is missing).
- `parse_pack_args`: default = 6 expressions; `--expressions` override parses a comma list; `-o` default points under `pet-image-output/`.
- **Failure isolation:** mock `call_api` to raise on exactly one expression → `generate_pack` continues and returns a partial result listing the failure.
- **Smoke:** `pack.py --dry-run` prints the plan (anchor source, the N expression prompts, sheet intent) and exits 0 without calling the API.

## 10. Skill-layer changes

- **`references/emoji-pack.md` (new):** when-to-use, the §8 recipe table, character-consistency rules, Chinese-text guidance + re-roll note, chibi anatomy guard, the two identity paths, the `pack.py` CLI shape, and the Mode A/B/C note.
- **`SKILL.md` (edit):** add `emoji-pack` to the step-1 classification and the reference-loading list; add a short "Emoji pack" fast-path line and a pointer to `emoji-pack.md`.
- **`package.json` (edit, optional):** add `"pack:dry-run"` and `"pack:validate"` npm scripts for parity with existing `cli:dry-run`.

## 11. File checklist

| Action | Path |
|---|---|
| new | `skills/pet-image-skill/scripts/pack.py` |
| new | `skills/pet-image-skill/references/emoji-pack.md` |
| new | `tests/test_pack.py` |
| edit | `skills/pet-image-skill/SKILL.md` |
| edit (optional) | `package.json` (npm scripts) |
| this spec | `docs/superpowers/specs/2026-06-19-pet-emoji-pack-design.md` |

## 12. Open questions

None — all resolved during brainstorming (form, identity source, text strategy, deliverable shape, approach).
