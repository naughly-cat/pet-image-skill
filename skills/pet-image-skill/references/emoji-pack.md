# Emoji Pack (表情包)

Load this when the user wants a **set of chat stickers / 表情包** of one pet — the same character showing several emotions (e.g. 开心/生气/委屈/困/震惊/调皮), usually with short Chinese captions. This differs from the single `sticker` preset (one die-cut sticker).

## When to use
- "给我家猫做一套表情包", "表情包九宫格", "chat stickers of my dog", a pack of reactions.
- You want **consistency across multiple images** of the same pet.

## Identity & consistency (most important)
Both paths converge on **one anchor image referenced by every expression** — consistency comes from the anchor, not from re-rolling.
- **Has a pet photo** → use it as the anchor (`-i pet.png`).
- **No photo** → provide `--breed`; the CLI first generates a neutral, full-body **character sheet (定妆照)** and uses it as the anchor.
- A request without either `-i` or `--breed` is rejected before any API call.

## Default expression set
| # | name | mood | face/body | caption |
|---|---|---|---|---|
| 1 | 开心 | happy | beaming open-mouth smile, happy squinted eyes, joyful bounce | `""` |
| 2 | 生气 | angry | furrowed brow, puffed cheeks, tiny angry puff, arms-crossed pout | `哼!` |
| 3 | 委屈 | wronged | big teary puppy eyes, pouty lip, head tilted down | `呜呜` |
| 4 | 困 | sleepy | half-closed droopy eyes, small "Z", nodding off | `困…` |
| 5 | 震惊 | shocked | wide round eyes, tiny open mouth, startled freeze | `?!` |
| 6 | 调皮 | smug | one-eyed wink, playful smirk, cheeky pose | `嘿嘿` |

Customize with `--expressions "开心,摸鱼,震惊"` (unknown names get a generic expression). A pack must contain **1–16** expressions. Curated names resolve to polished recipes from the emoji library (`references/emoji-library.md`), so e.g. `摸鱼` now carries a real face/body description and caption.

## Template presets (主题模板)

For one-tap themed packs, use `--template <id-or-name>` instead of listing expressions. Templates are curated combinations of library names defined in `references/emoji-templates.md`.

| id | name | members |
|---|---|---|
| `office-worker` | 职场打工人 | 摸鱼、想下班、爆肝、周一综合征、发薪日、被Diss |
| `greetings` | 社交问候 | 早安、晚安、谢谢、对不起、生日快乐、恭喜 |
| `basic-emotions` | 情绪大全 | 开心、难过、生气、惊讶、害怕、得意、害羞、思考 |
| `festival-memes` | 节日热梗 | 新年好、圣诞快乐、awsl、yyds、破防、万圣节 |

```bash
# list every available preset
pet-image-pack --list-templates

# generate a themed pack from a photo
pet-image-pack -i my-pet.png --template office-worker -o ./my-pack/

# or by Chinese display name
pet-image-pack --breed "Shiba Inu" --template 节日热梗
```

- `--template` and `--expressions` are mutually exclusive.
- See the library (`references/emoji-library.md`) for the full set of curated expressions; new ones are welcome via PR. After editing either file, run `npm run sync:data` to refresh the packaged mirror.

## Chinese text
GPT Image 2 renders Chinese unreliably. Keep captions **short, large, bold, high-contrast**. If a caption comes out garbled, **re-roll just that one expression** (pack.py isolates failures).

## Anatomy guard
Every prompt carries: correct limb/paw count, no extra or fused digits, no warped face, clean silhouette — chibi sticker proportions.

## CLI (Mode A)
```bash
# from a reference photo
pet-image-pack \
  -i my-pet.png --expressions "开心,生气,委屈,困,震惊,调皮" -o ./my-pack/

# no photo → generate a character sheet first
pet-image-pack \
  --breed "Shiba Inu" --markers "red-sesame coat, white bib, curled tail" -o ./shiba-pack/

# copied Agent Skill fallback
python3 skills/pet-image-skill/scripts/pack.py --breed "Shiba Inu" --dry-run
```
- Each successful expression is written separately in PNG, JPEG, or WebP.
- The optional contact sheet is always PNG; `--no-sheet` skips it.
- Pack sizes must be square: `square`, `1k`, `2k`, or a valid square literal.
- `--dry-run` prints the plan without calling the API.
- A single failed expression does not abort the pack; the summary lists successes and failures.

## Output limitation

`gpt-image-2` does not support a transparent background. These outputs are reaction images / chat-sticker artwork, not transparent ready-to-upload sticker files. Native WeChat, Telegram, LINE, and WhatsApp export is outside this workflow.

## Modes B / C (no local key)
Use the recipe above to write the per-expression prompts yourself and hand them to the host image tool (Mode B), or output the structured prompts for the user to run elsewhere (Mode C). Anchor identity by referencing the same photo / character sheet in every prompt.
