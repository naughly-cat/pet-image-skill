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
