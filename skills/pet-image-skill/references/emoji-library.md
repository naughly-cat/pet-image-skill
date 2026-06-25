# Emoji Library (表情素材库)

The authoritative source of reusable pet expressions for emoji packs. Each entry is a fully-specified `Expression(name, emotion, face, text)` — the same four-field model `pack.py` uses internally — so any name here is resolved to a polished face/body prompt and an optional Chinese caption instead of degrading to a generic description.

## How it works
- This file is the **single source of truth**. Humans and Agents edit it directly; contributions via PR are welcome.
- `scripts/sync-emoji-data.js` copies the JSON block below into `src/pet_image_cli/data/emoji-library.json`, which ships with the installed package (`importlib.resources`). CI enforces the two stay in sync.
- At runtime `pack.py` resolves names with this priority: **library entry → code-bundled defaults → generic fallback**. So `--expressions "摸鱼"` now hits a curated `摸鱼` recipe instead of the empty fallback.
- Template presets (`emoji-templates.md`) reference library names by `name`; they never duplicate `face`/`text`.

## Schema
Each object in `expressions[]`:
| field | required | meaning |
|---|---|---|
| `name` | yes | Unique Chinese label used by `--expressions` and templates (e.g. `摸鱼`). Must be unique across the whole library. |
| `emotion` | yes | English mood word used in the assembled prompt (`happy`, `slacking`). Drives the article (`a`/`an`). |
| `face` | yes | English face/body prompt fragment appended to the identity + style clauses. |
| `text` | no | Short Chinese caption baked into the image. Omit or leave `""` for none. Keep it short, large, bold, high-contrast (see `emoji-pack.md` § Chinese text). |

A pack must contain **1–16** expressions (`pack.py` `MAX_EXPRESSIONS`). Template references must all resolve to a library `name`.

## Preview

### Basic emotions (the default six — kept byte-identical for backward compatibility)
| name | emotion | text |
|---|---|---|
| 开心 | happy | `""` |
| 生气 | angry | `哼!` |
| 委屈 | wronged | `呜呜` |
| 困 | sleepy | `困…` |
| 震惊 | shocked | `?!` |
| 调皮 | smug | `嘿嘿` |

### Extended emotions
| name | emotion | text |
|---|---|---|
| 难过 | sad | `""` |
| 得意 | proud | `哼哼` |
| 害羞 | shy | `""` |
| 惊讶 | surprised | `!` |
| 害怕 | scared | `""` |
| 无语 | speechless | `…` |
| 思考 | thinking | `""` |
| 饿 | hungry | `饿` |
| 晕 | dizzy | `晕` |
| 鼓掌 | clapping | `啪啪` |

### Workplace (职场)
| name | emotion | text |
|---|---|---|
| 摸鱼 | slacking | `摸鱼` |
| 想下班 | wanting-to-leave | `想下班` |
| 爆肝 | grinding | `爆肝` |
| 周一综合征 | monday-blues | `周一` |
| 发薪日 | payday | `发薪啦` |
| 被Diss | dissed | `…` |
| 开会中 | in-meeting | `…` |

### Social greetings (社交问候)
| name | emotion | text |
|---|---|---|
| 早安 | good-morning | `早安` |
| 晚安 | good-night | `晚安` |
| 谢谢 | thankful | `谢谢` |
| 对不起 | sorry | `对不起` |
| 生日快乐 | happy-birthday | `生日快乐` |
| 恭喜 | congratulating | `恭喜` |

### Festival & memes (节日热梗)
| name | emotion | text |
|---|---|---|
| 新年好 | happy-new-year | `新年好` |
| 圣诞快乐 | merry-christmas | `圣诞快乐` |
| 万圣节 | halloween | `不给糖就捣蛋` |
| awsl | overwhelmed | `awsl` |
| yyds | goat | `yyds` |
| 破防 | broken-down | `破防了` |

## Data

```json
{
  "version": 1,
  "expressions": [
    {"name": "开心", "emotion": "happy", "face": "beaming open-mouth smile, happy squinted eyes, joyful bounce", "text": ""},
    {"name": "生气", "emotion": "angry", "face": "furrowed brow, puffed cheeks, tiny angry puff, arms-crossed pout", "text": "哼!"},
    {"name": "委屈", "emotion": "wronged", "face": "big teary puppy eyes, pouty lip, head tilted down, slightly watery eyes", "text": "呜呜"},
    {"name": "困", "emotion": "sleepy", "face": "half-closed droopy eyes, a small \"Z\" floating nearby, slumped and nodding off", "text": "困…"},
    {"name": "震惊", "emotion": "shocked", "face": "wide round eyes, tiny open mouth, startled frozen pose", "text": "?!"},
    {"name": "调皮", "emotion": "smug", "face": "one-eyed wink, playful smirk, cheeky mischievous pose", "text": "嘿嘿"},
    {"name": "难过", "emotion": "sad", "face": "downturned eyes, a single big tear rolling down, droopy ears, slumped sad posture looking down at the ground", "text": ""},
    {"name": "得意", "emotion": "proud", "face": "puffed chest, chin held high, closed-eye smug grin, tiny flexed arm showing off, victorious little pose", "text": "哼哼"},
    {"name": "害羞", "emotion": "shy", "face": "blushing red cheeks, both paws covering the face with eyes peeking through, timid bashful smile, head ducked down", "text": ""},
    {"name": "惊讶", "emotion": "surprised", "face": "wide-open round eyes, tiny O-shaped mouth, ears perked straight up, paws lifted mid-step in a startled freeze", "text": "!"},
    {"name": "害怕", "emotion": "scared", "face": "trembling posture, fur standing on end, wide worried eyes, shrinking back with tail tucked, a tiny sweat drop", "text": ""},
    {"name": "无语", "emotion": "speechless", "face": "deadpan flat stare, half-lidded bored eyes, mouth a flat unimpressed line, slumped shoulders, a tiny sweat drop", "text": "…"},
    {"name": "思考", "emotion": "thinking", "face": "one paw on chin, eyes looking up and to the side, tilted head, a tiny lightbulb or question mark, deep-in-thought pose", "text": ""},
    {"name": "饿", "emotion": "hungry", "face": "hollow grumbling tummy, drooling with tongue out, wide eager eyes staring at food, a tiny drool drop, hungry desperate lean", "text": "饿"},
    {"name": "晕", "emotion": "dizzy", "face": "spiral-eyed dizzy swirls in both eyes, wobbly off-balance lean, tiny stars circling the head, tongue sticking out, about to faint", "text": "晕"},
    {"name": "鼓掌", "emotion": "clapping", "face": "both front paws clapping together in applause, big happy open smile, sparkling eyes, cheerful celebratory bounce", "text": "啪啪"},
    {"name": "摸鱼", "emotion": "slacking", "face": "sneaky guilty grin, one eye peeking sideways, pretending to type while hiding a tiny phone under the desk, pleased-but-nervous look", "text": "摸鱼"},
    {"name": "想下班", "emotion": "wanting-to-leave", "face": "staring at the clock with desperate eyes, slumped over the desk, chin resting on crossed paws, a tiny countdown thought bubble", "text": "想下班"},
    {"name": "爆肝", "emotion": "grinding", "face": "deep dark eye bags, messy fur, juggling a coffee cup and paperwork, determined crazed focus, tiny sweat drops", "text": "爆肝"},
    {"name": "周一综合征", "emotion": "monday-blues", "face": "slumped lifeless posture, droopy barely-open eyes, messy bed-head fur, dragging paws, a tiny broken-spirit aura", "text": "周一"},
    {"name": "发薪日", "emotion": "payday", "face": "beaming huge open smile, eyes turned into happy stars, paws clutching a tiny money bag, joyful jumping bounce, sparkles", "text": "发薪啦"},
    {"name": "被Diss", "emotion": "dissed", "face": "shocked hurt expression, a tiny crack on the chest, ears drooping flat, watery eyes, shrinking back in a wounded pose", "text": "…"},
    {"name": "开会中", "emotion": "in-meeting", "face": "bored deadpan expression inside a tiny meeting room, head resting on one paw, doodling on paper, half-asleep glazed eyes", "text": "…"},
    {"name": "早安", "emotion": "good-morning", "face": "bright wide-awake smile, perked-up ears, a tiny sun rising behind, stretching arms up, fresh morning energy, sparkles", "text": "早安"},
    {"name": "晚安", "emotion": "good-night", "face": "peaceful closed-eye smile, a tiny crescent moon and stars floating above, paws tucked under chin curled up asleep, cozy", "text": "晚安"},
    {"name": "谢谢", "emotion": "thankful", "face": "grateful closed-eye smile, both paws pressed together in a thankful gesture, a slight happy bow, a warm glowing heart", "text": "谢谢"},
    {"name": "对不起", "emotion": "sorry", "face": "apologetic downturned eyes, paws clasped together pleading, a tiny sweat drop, head bowed low, regretful guilty pout", "text": "对不起"},
    {"name": "生日快乐", "emotion": "happy-birthday", "face": "beaming joyful smile, wearing a tiny pointy party hat, paws reaching toward a small birthday cake with one lit candle, confetti", "text": "生日快乐"},
    {"name": "恭喜", "emotion": "congratulating", "face": "triumphant closed-eye grin, both paws raised in a celebratory gesture, tiny confetti and streamers, a joyful bow, sparkles", "text": "恭喜"},
    {"name": "新年好", "emotion": "happy-new-year", "face": "festive joyful smile, a tiny red envelope in one paw, scattered gold coins and lanterns, warm celebratory glow", "text": "新年好"},
    {"name": "圣诞快乐", "emotion": "merry-christmas", "face": "cheery rosy-cheeked smile, wearing a tiny red Santa hat, paws holding a small gift box, snowflakes and a mini tree", "text": "圣诞快乐"},
    {"name": "万圣节", "emotion": "halloween", "face": "playful mischievous grin, wearing a tiny pumpkin hat, paws holding a small jack-o-lantern bucket, spooky-cute bats", "text": "不给糖就捣蛋"},
    {"name": "awsl", "emotion": "overwhelmed", "face": "overwhelmed collapsing-swoon pose, one paw on the chest, big sparkling teary eyes, tiny hearts and sparkles exploding around, exaggerated cute overload", "text": "awsl"},
    {"name": "yyds", "emotion": "goat", "face": "proud chest-puffed triumphant stance, both paws raised high, a glowing golden aura, adoring starry eyes, sparkles", "text": "yyds"},
    {"name": "破防", "emotion": "broken-down", "face": "cracked-shattered emotional expression, tears bursting out in streams, mouth wide open wailing, tiny broken-heart pieces flying", "text": "破防了"}
  ]
}
```
