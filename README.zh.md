<div align="center">

# pet-image-skill

**把宠物照片变成头像、贴纸、壁纸、纪念画，也能生成品种准确的宠物肖像。**

*GPT Image 2 CLI · 参考图编辑 · 品种精准提示词库 · Claude / ChatGPT / Cursor / Codex*

[English](README.md)

[![License: Apache--2.0](https://img.shields.io/badge/License-Apache--2.0-7c5cfc?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?style=flat-square)](pyproject.toml)
[![提示词](https://img.shields.io/badge/提示词-30-ff6b6b?style=flat-square)](#内容结构)
[![示例图](https://img.shields.io/badge/示例图-30-6bcb77?style=flat-square)](#效果展示)
[![CI](https://github.com/codergl/pet-image-skill/actions/workflows/validate-prompts.yml/badge.svg)](https://github.com/codergl/pet-image-skill/actions)

</div>

---

## 效果展示

| 棚拍肖像 | 水彩贺卡 | 3D 贴纸 |
|---|---|---|
| ![英短棚拍肖像](skills/pet-image-skill/references/examples/cats/no01.png) | ![橘猫水彩贺卡](skills/pet-image-skill/references/examples/cats/no03.png) | ![柯基 3D 贴纸](skills/pet-image-skill/references/examples/dogs/no09.png) |
| 赛博社交图 | 兔子贺卡 | 异宠赛博 |
| ![哈士奇赛博社交图](skills/pet-image-skill/references/examples/dogs/no10.png) | ![荷兰垂耳兔水彩贺卡](skills/pet-image-skill/references/examples/rabbits/no13.png) | ![变色龙赛博壁纸](skills/pet-image-skill/references/examples/exotic/no27.png) |

当前已随包附带 30 张示例图。

## 为什么需要这个 Skill

通用图像提示词经常把具体宠物变成普通动物。`pet-image-skill` 重点解决“像不像我家宠物”和“品种准不准”：

| 能力 | 含义 |
|---|---|
| 宠物照片编辑 | 用 `-i pet.png` 保留宠物身份，同时改变风格、背景或用途。 |
| 可直接运行 | 设置 `OPENAI_API_KEY` 后，`pet-image` / `scripts/generate.py` 可以直接调用 GPT Image 2。 |
| 品种准确 | 每条模板写明毛色、眼睛、耳型、体态、比例等品种标志。 |
| 解剖安全 | 提示词包含防畸形约束，减少怪脸、多腿、变形爪。 |
| 宿主兜底 | 没有本地 Key 或 Python 时，也可以作为高质量 prompt skill 交给 ChatGPT、Claude、Cursor、Codex 出图。 |

## 快速上手

### 1. 不调用 API 先预览请求

```bash
cd pet-image-skill
python3 skills/pet-image-skill/scripts/generate.py \
  --dry-run \
  -p "soft studio avatar" \
  --preset avatar \
  --breed "Shiba Inu" \
  --pet-name "Mochi"
```

### 2. 直接生成图片

```bash
export OPENAI_API_KEY="sk-..."

python3 skills/pet-image-skill/scripts/generate.py \
  -p "soft studio avatar" \
  --preset avatar \
  --breed "Shiba Inu" \
  --pet-name "Mochi" \
  -f mochi-avatar.png
```

### 3. 把宠物照片变成贴纸

```bash
python3 skills/pet-image-skill/scripts/generate.py \
  -p "turn this pet into a cheerful die-cut sticker" \
  -i my-pet.png \
  --preset sticker \
  -f sticker.png
```

### 4. 只替换背景

```bash
python3 skills/pet-image-skill/scripts/generate.py \
  -p "replace the background with a quiet flower garden; keep the pet unchanged" \
  -i my-pet.png \
  -m background-mask.png \
  --preset portrait \
  -f garden-portrait.png
```

## 安装

### 作为 Python CLI

```bash
cd pet-image-skill
python3 -m pip install -e .
pet-image --help
```

仓库发布后也可以：

```bash
uvx --from git+https://github.com/codergl/pet-image-skill pet-image -p "a Corgi sticker" --preset sticker
```

### 作为 Agent Skill

```bash
ln -s "$(pwd)/skills/pet-image-skill" ~/.claude/skills/pet-image-skill
```

ChatGPT、Codex、Cursor、Gemini CLI、OpenCode 可复制或引用 `skills/pet-image-skill/SKILL.md` 及其 `references/`、`scripts/` 目录。

## 运行模式

```bash
node skills/pet-image-skill/scripts/check-mode.js --json
```

| 模式 | 何时 | 发生什么 |
|---|---|---|
| A · 本地渲染 | 有 `OPENAI_API_KEY` 且本地 CLI 可用 | 调用 `pet-image` 或 `scripts/generate.py` 直接生成/编辑图片。 |
| B · 宿主出图 | 宿主有图像工具，或用户不想使用本地 Key | Skill 写好最终提示词，交给宿主图像工具。 |
| C · 纯顾问 | 无 Key、无宿主图像工具 | 只输出结构化 JSON + 普通提示词，绝不假装已出图。 |

## 常用工作流

```bash
# 头像
pet-image -p "premium profile avatar" -i pet.png --preset avatar --breed "British Shorthair"

# 贴纸
pet-image -p "cute die-cut sticker with playful expression" -i pet.png --preset sticker

# 手机壁纸
pet-image -p "cinematic autumn park wallpaper" -i pet.png --preset wallpaper --size tall

# 纪念画
pet-image -p "warm peaceful memorial portrait with soft golden light" -i pet.png --preset memorial
```

## 内容结构

```
pet-image-skill/
├── pyproject.toml
├── src/pet_image_cli/cli.py
├── tests/test_cli.py
└── skills/pet-image-skill/
    ├── SKILL.md
    ├── scripts/
    │   ├── generate.py
    │   ├── check-mode.js
    │   └── validate-prompts.js
    └── references/
        ├── gallery.md
        ├── craft.md
        ├── pet-breeds.md
        ├── workflows.md
        ├── cats/ dogs/ rabbits/ birds/ exotic/
        └── examples/
```

图库包含 30 条结构化提示词，覆盖 5 类宠物和 8 种当前风格。每条都是独立 Markdown 模板，包含元数据、JSON 提示词字段、变体和避坑说明。

## 开发与校验

```bash
npm run validate
python3 -m unittest discover -s tests -v
python3 skills/pet-image-skill/scripts/generate.py --help
npm pack --dry-run
```

公开发布前，补齐完整视觉图库：

```bash
# 配置 GEMINI_API_KEY 后执行
npm run examples:generate-missing
npm run validate:examples
```

只有 30 条 prompt 全部拥有真实随包示例图、且不再包含 `preview pending` 标记时，`validate:examples` 才会通过。

## 参与贡献

欢迎贡献：

- 新的品种准确提示词模板
- 已生成的示例图
- 宠物参考图编辑工作流
- CLI 改进和 smoke test

见 [CONTRIBUTING.zh.md](CONTRIBUTING.zh.md) / [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

[Apache-2.0](LICENSE) © codergl
