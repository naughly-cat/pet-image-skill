<div align="center">

# pet-image-skill

**Turn pet photos into polished avatars, reaction-image emoji packs, stickers, wallpapers, memorial art, and breed-accurate portraits.**

*A runnable GPT Image 2 pet-image workflow for Claude, ChatGPT, Cursor, Codex, and local CLI users.*

[中文文档](README.zh.md)

[![License: Apache--2.0](https://img.shields.io/badge/License-Apache--2.0-7c5cfc?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?style=flat-square)](pyproject.toml)
[![Prompts](https://img.shields.io/badge/Prompts-30-ff6b6b?style=flat-square)](#whats-inside)
[![Examples](https://img.shields.io/badge/Examples-30-6bcb77?style=flat-square)](#full-gallery)
[![Expressions](https://img.shields.io/badge/Emoji_Expressions-35-f59e0b?style=flat-square)](#emoji-pack-details)
[![Templates](https://img.shields.io/badge/Pack_Templates-4-10b981?style=flat-square)](#emoji-pack-details)
[![CI](https://github.com/naughly-cat/pet-image-skill/actions/workflows/validate-prompts.yml/badge.svg)](https://github.com/naughly-cat/pet-image-skill/actions)

<p>
  <a href="#quick-start"><strong>Quick Start</strong></a> ·
  <a href="#full-gallery"><strong>Full Gallery</strong></a> ·
  <a href="#emoji-pack-details"><strong>Emoji Packs</strong></a> ·
  <a href="#install"><strong>Install</strong></a> ·
  <a href="#contributing"><strong>Contribute</strong></a>
</p>

<img src="docs/assets/gallery-mosaic.jpg" alt="pet-image-skill gallery mosaic with 30 generated pet examples" width="100%">

**30 curated pet prompts · 35 emoji expressions · 4 pack templates · 30 bundled examples · local GPT Image 2 rendering · host-tool fallback**

</div>

---

## What You Get

Generic image prompts often turn a specific pet into a generic animal. `pet-image-skill` is built for the pet workflows people actually want: profile avatars, multi-expression emoji packs, stickers, phone wallpapers, social posts, greeting cards, and memorial portraits.

| Feature | What it means |
|---|---|
| Photo-to-art workflows | Use `-i pet.png` to preserve identity while changing style, background, format, or use case. |
| Consistent emoji packs | Generate 1–16 square reactions from one pet identity anchor, plus a PNG contact sheet. One-tap themed presets (`--template`) and a curated expression library. |
| Ready-to-run CLIs | `pet-image`, `pet-image-pack`, and their skill launchers call GPT Image 2 directly when `OPENAI_API_KEY` is set. |
| Breed-accurate prompts | Each template names exact breed markers such as coat, eyes, ears, body shape, and proportions. |
| Pet-safe anatomy | Prompt guards reduce warped faces, extra limbs, mutant paws, and broken body structure. |
| Agent-ready fallback | No local key? Use the same skill as a high-quality prompt writer for ChatGPT, Claude, Cursor, or Codex image tools. |
| Visual proof | All 30 prompt templates include bundled example images so users can judge the style before running anything. |

## v1.1 Highlights

- New `pet-image-pack` console command and `skills/pet-image-skill/scripts/pack.py` launcher.
- 35 curated Chinese reaction expressions, including basic emotions, workplace memes, greetings, festivals, and internet slang.
- 4 one-tap themed templates: `office-worker`, `greetings`, `basic-emotions`, and `festival-memes`.
- Pack generation uses one identity anchor for every expression. If no photo is supplied, the CLI generates a neutral character sheet from `--breed` first.
- Expression failures are isolated; one bad API result does not discard the whole pack.
- `npm run sync:data:check`, `npm run validate`, and `npm run package:dry-run` keep the public skill, packaged JSON mirrors, and npm tarball in sync.

## Quick Start

### 1. Try without API calls

```bash
cd pet-image-skill
python3 skills/pet-image-skill/scripts/generate.py \
  --dry-run \
  -p "soft studio avatar" \
  --preset avatar \
  --breed "Shiba Inu" \
  --pet-name "Mochi"
```

### 2. Render with GPT Image 2

```bash
export OPENAI_API_KEY="sk-..."

python3 skills/pet-image-skill/scripts/generate.py \
  -p "soft studio avatar" \
  --preset avatar \
  --breed "Shiba Inu" \
  --pet-name "Mochi" \
  -f mochi-avatar.png
```

### 3. Turn your pet photo into a sticker

```bash
python3 skills/pet-image-skill/scripts/generate.py \
  -p "turn this pet into a cheerful die-cut sticker" \
  -i my-pet.png \
  --preset sticker \
  -f sticker.png
```

### 4. Replace only the background

```bash
python3 skills/pet-image-skill/scripts/generate.py \
  -p "replace the background with a quiet flower garden; keep the pet unchanged" \
  -i my-pet.png \
  -m background-mask.png \
  --preset portrait \
  -f garden-portrait.png
```

### 5. Generate a consistent emoji pack

```bash
# Preview first: no API call and no output directory created
pet-image-pack --dry-run \
  --breed "Shiba Inu" \
  --expressions "开心,生气,委屈,困,震惊,调皮"

# Render from a real pet photo
pet-image-pack \
  -i my-pet.png \
  --expressions "开心,生气,委屈,困,震惊,调皮" \
  -o ./my-pet-pack/

# Or use a one-tap themed preset
pet-image-pack --list-templates
pet-image-pack -i my-pet.png --template office-worker -o ./my-pet-pack/
```

## Full Gallery

All 30 generated examples are bundled in the repository under `skills/pet-image-skill/references/examples/`.

### Cats

| British Shorthair studio portrait | Ragdoll garden portrait | Orange tabby watercolor |
|---|---|---|
| ![British Shorthair studio portrait](skills/pet-image-skill/references/examples/cats/no01.png) | ![Ragdoll in a blooming garden](skills/pet-image-skill/references/examples/cats/no02.png) | ![Orange tabby watercolor on a windowsill](skills/pet-image-skill/references/examples/cats/no03.png) |
| Persian oil portrait | Scottish Fold anime sticker | Tuxedo cyberpunk wallpaper |
| ![Persian cat Renaissance oil portrait](skills/pet-image-skill/references/examples/cats/no04.png) | ![Scottish Fold cherry blossom anime sticker](skills/pet-image-skill/references/examples/cats/no05.png) | ![Tuxedo cat in neon cyberpunk alley](skills/pet-image-skill/references/examples/cats/no06.png) |

### Dogs

| Golden Retriever autumn park | Shiba Inu avatar | Corgi 3D sticker |
|---|---|---|
| ![Golden Retriever in an autumn park](skills/pet-image-skill/references/examples/dogs/no07.png) | ![Shiba Inu healing smile close-up](skills/pet-image-skill/references/examples/dogs/no08.png) | ![Corgi stylized 3D sticker](skills/pet-image-skill/references/examples/dogs/no09.png) |
| Husky cyberpunk social | Samoyed snow wallpaper | Border Collie watercolor |
| ![Husky neon DJ booth](skills/pet-image-skill/references/examples/dogs/no10.png) | ![Samoyed in pristine snow](skills/pet-image-skill/references/examples/dogs/no11.png) | ![Border Collie watercolor lavender field](skills/pet-image-skill/references/examples/dogs/no12.png) |

### Rabbits

| Holland Lop meadow card | Grey rabbit moon wallpaper | Brown Lop anime sticker |
|---|---|---|
| ![Holland Lop in a wildflower meadow](skills/pet-image-skill/references/examples/rabbits/no13.png) | ![Grey rabbit under a full moon](skills/pet-image-skill/references/examples/rabbits/no14.png) | ![Brown Lop anime strawberry world](skills/pet-image-skill/references/examples/rabbits/no15.png) |
| Netherland Dwarf teacup | White rabbit 3D explorer | Lionhead spring card |
| ![Netherland Dwarf in a teacup](skills/pet-image-skill/references/examples/rabbits/no16.png) | ![White rabbit 3D explorer](skills/pet-image-skill/references/examples/rabbits/no17.png) | ![Lionhead rabbit spring holiday card](skills/pet-image-skill/references/examples/rabbits/no18.png) |

### Birds

| Blue-and-gold Macaw | Eagle owl moon portrait | Lovebirds watercolor |
|---|---|---|
| ![Blue-and-gold Macaw on a tropical branch](skills/pet-image-skill/references/examples/birds/no19.png) | ![Eagle owl in moonlight](skills/pet-image-skill/references/examples/birds/no20.png) | ![Lovebirds on a cherry branch watercolor](skills/pet-image-skill/references/examples/birds/no21.png) |
| Kingfisher ink watercolor | Chibi baby owl wizard | Baby penguin 3D |
| ![Kingfisher at a lotus pond ink watercolor](skills/pet-image-skill/references/examples/birds/no22.png) | ![Chibi baby owl anime wizard](skills/pet-image-skill/references/examples/birds/no23.png) | ![3D baby penguin on ice](skills/pet-image-skill/references/examples/birds/no24.png) |

### Exotic Pets

| Syrian hamster 3D house | Hedgehog baker sticker | Panther chameleon cyberpunk |
|---|---|---|
| ![Syrian hamster in a cozy 3D house](skills/pet-image-skill/references/examples/exotic/no25.png) | ![Hedgehog 3D baker](skills/pet-image-skill/references/examples/exotic/no26.png) | ![Panther chameleon bioluminescent cyberpunk](skills/pet-image-skill/references/examples/exotic/no27.png) |
| Mechanical butterfly | Chinchilla forest spirit | Ryukin goldfish ink watercolor |
| ![Mechanical butterfly steampunk cyberpunk](skills/pet-image-skill/references/examples/exotic/no28.png) | ![Chinchilla storybook forest spirit](skills/pet-image-skill/references/examples/exotic/no29.png) | ![Ryukin goldfish Chinese ink watercolor](skills/pet-image-skill/references/examples/exotic/no30.png) |

## Install

### As a Python CLI

```bash
cd pet-image-skill
python3 -m pip install -e .
pet-image --help
pet-image-pack --help
```

Or, after publishing the repo:

```bash
uvx --from git+https://github.com/naughly-cat/pet-image-skill pet-image -p "a Corgi sticker" --preset sticker
uvx --from git+https://github.com/naughly-cat/pet-image-skill pet-image-pack --breed "Shiba Inu" --dry-run
```

### As an Agent Skill

```bash
ln -s "$(pwd)/skills/pet-image-skill" ~/.claude/skills/pet-image-skill
```

For ChatGPT, Codex, Cursor, Gemini CLI, or OpenCode, copy/reference `skills/pet-image-skill/SKILL.md` and its `references/` + `scripts/` folders.

## Render Modes

Probe with:

```bash
node skills/pet-image-skill/scripts/check-mode.js --json
```

| Mode | When | What happens |
|---|---|---|
| A · local-render | `OPENAI_API_KEY` is set and local CLI is available | Call `pet-image` / `scripts/generate.py`, or `pet-image-pack` / `scripts/pack.py` for emoji packs. |
| B · host-delegate | Host has an image tool or user avoids local key use | Skill writes the final prompt and hands it to the host image tool. |
| C · advisor-only | No key and no host image tool | Skill outputs structured JSON + plain prompt. It never pretends an image was generated. |

## Common Workflows

```bash
# Avatar
pet-image -p "premium profile avatar" -i pet.png --preset avatar --breed "British Shorthair"

# Sticker
pet-image -p "cute die-cut sticker with playful expression" -i pet.png --preset sticker

# Phone wallpaper
pet-image -p "cinematic autumn park wallpaper" -i pet.png --preset wallpaper --size tall

# Memorial portrait
pet-image -p "warm peaceful memorial portrait with soft golden light" -i pet.png --preset memorial

# Six-expression emoji pack
pet-image-pack -i pet.png --expressions "开心,生气,委屈,困,震惊,调皮" -o ./pet-pack/

# Themed preset (one tap)
pet-image-pack -i pet.png --template office-worker -o ./pet-pack/
```

## Emoji Pack Details

Emoji packs are different from the single-image `--preset sticker` flow. They create a set of square reaction images for the same pet identity, optionally with a PNG contact sheet.

| Topic | Current behavior |
|---|---|
| Identity source | Use `-i pet.png` for a real pet, or `--breed` to generate a reusable character sheet first. |
| Expression count | 1–16 expressions per pack. The default six are `开心,生气,委屈,困,震惊,调皮`. |
| Curated library | 35 expressions in `references/emoji-library.md`, mirrored into `src/pet_image_cli/data/emoji-library.json`. |
| Templates | 4 themed presets in `references/emoji-templates.md`, mirrored into `src/pet_image_cli/data/emoji-templates.json`. |
| Contact sheet | Enabled by default; pass `--no-sheet` to skip it. |
| Safe output | Output paths are contained under the chosen pack directory and existing files are not overwritten. |

Template presets:

| id | Chinese name | count | use case |
|---|---|---:|---|
| `office-worker` | 职场打工人 | 6 | Workplace chat and social replies. |
| `greetings` | 社交问候 | 6 | Daily greetings, thanks, apologies, birthdays, congratulations. |
| `basic-emotions` | 情绪大全 | 8 | Broader basic emotion coverage than the default six. |
| `festival-memes` | 节日热梗 | 6 | Holiday greetings and Chinese internet memes. |

Useful commands:

```bash
pet-image-pack --list-templates
pet-image-pack --dry-run --breed "Shiba Inu" --template office-worker
pet-image-pack -i pet.png --template greetings -o ./pet-greetings/
pet-image-pack -i pet.png --expressions "开心,摸鱼,发薪日,破防" -o ./custom-pack/
```

When editing the expression library or template presets, edit the Markdown source files first and then refresh the packaged mirrors:

```bash
npm run sync:data
npm run sync:data:check
```

### Emoji-pack output limitation

`gpt-image-2` currently does not support a transparent background. Emoji-pack outputs are square reaction images/chat-sticker artwork, not transparent ready-to-upload WeChat, Telegram, LINE, or WhatsApp sticker files. The contact sheet is always PNG.

## What's Inside

```
pet-image-skill/
├── pyproject.toml
├── src/pet_image_cli/
│   ├── cli.py
│   ├── pack.py
│   └── data/
│       ├── emoji-library.json
│       └── emoji-templates.json
├── tests/
│   ├── test_cli.py
│   ├── test_pack.py
│   └── test_pack_launcher.py
└── skills/pet-image-skill/
    ├── SKILL.md
    ├── scripts/
    │   ├── generate.py
    │   ├── pack.py
    │   ├── check-mode.js
    │   └── validate-prompts.js
    └── references/
        ├── gallery.md
        ├── craft.md
        ├── pet-breeds.md
        ├── workflows.md
        ├── emoji-pack.md
        ├── emoji-library.md      # curated expression library (source of truth)
        ├── emoji-templates.md    # themed pack presets (source of truth)
        ├── cats/ dogs/ rabbits/ birds/ exotic/
        └── examples/
```

The gallery contains 30 structured prompts across 5 species and 8 current styles. Each prompt is a standalone Markdown template with metadata, JSON prompt fields, variants, and pitfalls.

## Develop & Validate

```bash
npm run sync:data:check
npm run validate
python3 -m unittest discover -s tests -v
python3 skills/pet-image-skill/scripts/generate.py --help
python3 skills/pet-image-skill/scripts/pack.py --help
npm run pack:dry-run
npm run package:dry-run
```

Before a public release, verify the full visual gallery:

```bash
npm run validate:examples
npm run examples:list-missing
```

`validate:examples` passes only when all 30 prompt entries have real bundled images and no `preview pending` markers remain. `examples:list-missing` should report `0 missing examples`.

## Contributing

Contributions are welcome, especially:

- new breed-accurate prompt templates
- new emoji expressions and themed pack templates
- generated example images
- reference-photo editing workflows
- CLI improvements and smoke tests

See [CONTRIBUTING.md](CONTRIBUTING.md) / [中文贡献指南](CONTRIBUTING.zh.md).

## License

[Apache-2.0](LICENSE) © naughly-cat
