# Emoji Pack Templates (表情包主题预设)

One-tap themed emoji packs. Each template is a curated combination of library expression names — use `--template <id-or-name>` to generate the whole set at once instead of listing expressions by hand. Templates never duplicate `face`/`text`; they only reference names defined in `emoji-library.md`.

## How it works
- This file is the **single source of truth** for themed presets; `scripts/sync-emoji-data.js` mirrors its JSON into the installed package.
- At runtime `pack.py` resolves a template to its `expressions[]` names, then joins each name against the emoji library (`emoji-library.md`) to get the full recipe.
- A template and `--expressions` are mutually exclusive; pick one.
- `--list-templates` prints every available template (id, name, count) without calling the API.

## Schema
Each object in `templates[]`:
| field | required | meaning |
|---|---|---|
| `id` | yes | ASCII slug used by `--template`. Must be unique and match `^[a-z0-9]+(-[a-z0-9]+)*$`. |
| `name` | yes | Chinese display name; also accepted by `--template`. |
| `description` | yes | One-line description of the theme / use case. |
| `expressions` | yes | List of library `name` values, length 1–16. Every entry must exist in the emoji library. |

## Preview

| id | name | count | members |
|---|---|---|---|
| `office-worker` | 职场打工人 | 6 | 摸鱼、想下班、爆肝、周一综合征、发薪日、被Diss |
| `greetings` | 社交问候 | 6 | 早安、晚安、谢谢、对不起、生日快乐、恭喜 |
| `basic-emotions` | 情绪大全 | 8 | 开心、难过、生气、惊讶、害怕、得意、害羞、思考 |
| `festival-memes` | 节日热梗 | 6 | 新年好、圣诞快乐、awsl、yyds、破防、万圣节 |

## Data

```json
{
  "version": 1,
  "templates": [
    {
      "id": "office-worker",
      "name": "职场打工人",
      "description": "打工人日常六连，适合职场社交场景。",
      "expressions": ["摸鱼", "想下班", "爆肝", "周一综合征", "发薪日", "被Diss"]
    },
    {
      "id": "greetings",
      "name": "社交问候",
      "description": "日常社交礼仪六连，适合打招呼和感谢。",
      "expressions": ["早安", "晚安", "谢谢", "对不起", "生日快乐", "恭喜"]
    },
    {
      "id": "basic-emotions",
      "name": "情绪大全",
      "description": "八种基础情绪，颗粒度比默认六连更细。",
      "expressions": ["开心", "难过", "生气", "惊讶", "害怕", "得意", "害羞", "思考"]
    },
    {
      "id": "festival-memes",
      "name": "节日热梗",
      "description": "节日与网络热梗六连，适合娱乐传播。",
      "expressions": ["新年好", "圣诞快乐", "awsl", "yyds", "破防", "万圣节"]
    }
  ]
}
```
