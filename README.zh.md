<div align="center">

# pet-image-skill

**把宠物照片变成精致头像、多表情表情包、贴纸、壁纸、纪念画，也能生成品种准确的宠物肖像。**

*面向 Claude、ChatGPT、Cursor、Codex 和本地 CLI 的可运行 GPT Image 2 宠物图像工作流。*

[English](README.md)

[![License: Apache--2.0](https://img.shields.io/badge/License-Apache--2.0-7c5cfc?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?style=flat-square)](pyproject.toml)
[![提示词](https://img.shields.io/badge/提示词-30-ff6b6b?style=flat-square)](#内容结构)
[![示例图](https://img.shields.io/badge/示例图-30-6bcb77?style=flat-square)](#完整图库)
[![表情](https://img.shields.io/badge/表情-35-f59e0b?style=flat-square)](#表情包功能细节)
[![模板](https://img.shields.io/badge/表情包模板-4-10b981?style=flat-square)](#表情包功能细节)
[![CI](https://github.com/naughly-cat/pet-image-skill/actions/workflows/validate-prompts.yml/badge.svg)](https://github.com/naughly-cat/pet-image-skill/actions)

<p>
  <a href="#快速上手"><strong>快速上手</strong></a> ·
  <a href="#完整图库"><strong>完整图库</strong></a> ·
  <a href="#表情包功能细节"><strong>表情包</strong></a> ·
  <a href="#安装"><strong>安装</strong></a> ·
  <a href="#参与贡献"><strong>参与贡献</strong></a>
</p>

<img src="docs/assets/gallery-mosaic.jpg" alt="pet-image-skill 30 张宠物示例图拼图" width="100%">

**30 条精选宠物提示词 · 35 个表情 · 4 个表情包模板 · 30 张随包示例图 · 本地 GPT Image 2 渲染 · 宿主图像工具兜底**

</div>

---

## 能做什么

通用图像提示词经常把具体宠物变成普通动物。`pet-image-skill` 专门面向真实宠物工作流：头像、多表情表情包、贴纸、手机壁纸、社交图、贺卡、纪念肖像。

| 能力 | 含义 |
|---|---|
| 照片转艺术图 | 用 `-i pet.png` 保留宠物身份，同时改变风格、背景、画幅或用途。 |
| 一致性表情包 | 以同一宠物身份锚点生成 1–16 张方形表情，并附 PNG 联系表。支持一键主题预设（`--template`）与精选表情素材库。 |
| 可直接运行 | 设置 `OPENAI_API_KEY` 后，`pet-image`、`pet-image-pack` 及 skill 启动器可直接调用 GPT Image 2。 |
| 品种准确 | 每条模板写明毛色、眼睛、耳型、体态、比例等品种标志。 |
| 解剖安全 | 提示词包含防畸形约束，减少怪脸、多腿、变形爪和错误结构。 |
| Agent 兜底 | 没有本地 Key 时，也可作为高质量 prompt skill 交给 ChatGPT、Claude、Cursor、Codex 出图。 |
| 视觉可信 | 30 条模板都带真实示例图，用户能先看效果再决定是否使用。 |

## v1.1 新增能力

- 新增 `pet-image-pack` 命令行入口，以及 `skills/pet-image-skill/scripts/pack.py` skill 启动器。
- 新增 35 个精选中文表情，覆盖基础情绪、职场梗、问候、节日和网络热梗。
- 新增 4 个一键主题模板：`office-worker`、`greetings`、`basic-emotions`、`festival-memes`。
- 表情包生成会让所有表情复用同一个身份锚点；没有照片时，会先根据 `--breed` 生成一张中性定妆照。
- 单个表情失败不会丢掉整套表情包，结果摘要会列出成功和失败项。
- `npm run sync:data:check`、`npm run validate`、`npm run package:dry-run` 用于保证公开 skill、打包 JSON 镜像和 npm tarball 一致。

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

### 5. 生成身份一致的表情包

```bash
# 先预览：不调用 API，也不创建输出目录
pet-image-pack --dry-run \
  --breed "Shiba Inu" \
  --expressions "开心,生气,委屈,困,震惊,调皮"

# 基于真实宠物照片生成
pet-image-pack \
  -i my-pet.png \
  --expressions "开心,生气,委屈,困,震惊,调皮" \
  -o ./my-pet-pack/

# 或用一键主题预设
pet-image-pack --list-templates
pet-image-pack -i my-pet.png --template office-worker -o ./my-pet-pack/
```

## 完整图库

仓库已随包提供全部 30 张生成示例图，路径为 `skills/pet-image-skill/references/examples/`。

### 猫

| 英短棚拍肖像 | 布偶花园肖像 | 橘猫水彩 |
|---|---|---|
| ![英短棚拍肖像](skills/pet-image-skill/references/examples/cats/no01.png) | ![布偶猫花园肖像](skills/pet-image-skill/references/examples/cats/no02.png) | ![橘猫窗边水彩](skills/pet-image-skill/references/examples/cats/no03.png) |
| 波斯猫油画 | 折耳猫动漫贴纸 | 奶牛猫赛博壁纸 |
| ![波斯猫文艺复兴油画肖像](skills/pet-image-skill/references/examples/cats/no04.png) | ![折耳猫樱花动漫贴纸](skills/pet-image-skill/references/examples/cats/no05.png) | ![奶牛猫霓虹赛博巷道](skills/pet-image-skill/references/examples/cats/no06.png) |

### 狗

| 金毛秋日公园 | 柴犬头像 | 柯基 3D 贴纸 |
|---|---|---|
| ![金毛秋日公园肖像](skills/pet-image-skill/references/examples/dogs/no07.png) | ![柴犬治愈微笑头像](skills/pet-image-skill/references/examples/dogs/no08.png) | ![柯基风格化 3D 贴纸](skills/pet-image-skill/references/examples/dogs/no09.png) |
| 哈士奇赛博社交图 | 萨摩耶雪地壁纸 | 边牧水彩 |
| ![哈士奇霓虹 DJ 台](skills/pet-image-skill/references/examples/dogs/no10.png) | ![萨摩耶纯净雪地](skills/pet-image-skill/references/examples/dogs/no11.png) | ![边牧薰衣草田水彩](skills/pet-image-skill/references/examples/dogs/no12.png) |

### 兔子

| 荷兰垂耳兔草地贺卡 | 灰兔月夜壁纸 | 棕色垂耳兔动漫贴纸 |
|---|---|---|
| ![荷兰垂耳兔野花草地](skills/pet-image-skill/references/examples/rabbits/no13.png) | ![灰兔满月夜景](skills/pet-image-skill/references/examples/rabbits/no14.png) | ![棕色垂耳兔草莓动漫世界](skills/pet-image-skill/references/examples/rabbits/no15.png) |
| 侏儒兔茶杯 | 白兔 3D 探险家 | 狮子兔春日贺卡 |
| ![侏儒兔茶杯肖像](skills/pet-image-skill/references/examples/rabbits/no16.png) | ![白兔 3D 探险家](skills/pet-image-skill/references/examples/rabbits/no17.png) | ![狮子兔春日节庆贺卡](skills/pet-image-skill/references/examples/rabbits/no18.png) |

### 鸟

| 蓝黄金刚鹦鹉 | 雕鸮月光肖像 | 爱情鸟水彩 |
|---|---|---|
| ![蓝黄金刚鹦鹉热带树枝](skills/pet-image-skill/references/examples/birds/no19.png) | ![雕鸮月光肖像](skills/pet-image-skill/references/examples/birds/no20.png) | ![爱情鸟樱花枝水彩](skills/pet-image-skill/references/examples/birds/no21.png) |
| 翠鸟水墨 | Q 版猫头鹰魔法师 | 小企鹅 3D |
| ![翠鸟荷塘水墨](skills/pet-image-skill/references/examples/birds/no22.png) | ![Q 版小猫头鹰动漫魔法师](skills/pet-image-skill/references/examples/birds/no23.png) | ![3D 小企鹅冰面肖像](skills/pet-image-skill/references/examples/birds/no24.png) |

### 异宠

| 叙利亚仓鼠 3D 小屋 | 刺猬烘焙师贴纸 | 豹纹变色龙赛博图 |
|---|---|---|
| ![叙利亚仓鼠温馨 3D 小屋](skills/pet-image-skill/references/examples/exotic/no25.png) | ![刺猬 3D 烘焙师](skills/pet-image-skill/references/examples/exotic/no26.png) | ![豹纹变色龙生物荧光赛博场景](skills/pet-image-skill/references/examples/exotic/no27.png) |
| 机械蝴蝶 | 龙猫森林精灵 | 琉金金鱼水墨 |
| ![机械蝴蝶蒸汽朋克赛博图](skills/pet-image-skill/references/examples/exotic/no28.png) | ![龙猫故事书森林精灵](skills/pet-image-skill/references/examples/exotic/no29.png) | ![琉金金鱼中国水墨](skills/pet-image-skill/references/examples/exotic/no30.png) |

## 安装

### 作为 Python CLI

```bash
cd pet-image-skill
python3 -m pip install -e .
pet-image --help
pet-image-pack --help
```

仓库发布后也可以：

```bash
uvx --from git+https://github.com/naughly-cat/pet-image-skill pet-image -p "a Corgi sticker" --preset sticker
uvx --from git+https://github.com/naughly-cat/pet-image-skill pet-image-pack --breed "Shiba Inu" --dry-run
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
| A · 本地渲染 | 有 `OPENAI_API_KEY` 且本地 CLI 可用 | 调用 `pet-image` / `scripts/generate.py`，表情包使用 `pet-image-pack` / `scripts/pack.py`。 |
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

# 六张表情包
pet-image-pack -i pet.png --expressions "开心,生气,委屈,困,震惊,调皮" -o ./pet-pack/

# 主题预设（一键）
pet-image-pack -i pet.png --template office-worker -o ./pet-pack/
```

## 表情包功能细节

表情包不同于单张 `--preset sticker` 贴纸流程。它会为同一只宠物生成一组方形反应图，并可附带 PNG 联系表。

| 主题 | 当前行为 |
|---|---|
| 身份来源 | 用 `-i pet.png` 绑定真实宠物；没有照片时用 `--breed` 先生成可复用的定妆照。 |
| 表情数量 | 每套 1–16 个表情。默认六连为 `开心,生气,委屈,困,震惊,调皮`。 |
| 精选表情库 | 35 个表情定义在 `references/emoji-library.md`，并同步到 `src/pet_image_cli/data/emoji-library.json`。 |
| 主题模板 | 4 个主题预设定义在 `references/emoji-templates.md`，并同步到 `src/pet_image_cli/data/emoji-templates.json`。 |
| 联系表 | 默认生成；使用 `--no-sheet` 可关闭。 |
| 输出安全 | 输出路径限制在指定目录内，不覆盖已有文件。 |

主题模板：

| id | 中文名 | 数量 | 用途 |
|---|---|---:|---|
| `office-worker` | 职场打工人 | 6 | 职场聊天和日常回复。 |
| `greetings` | 社交问候 | 6 | 早晚安、感谢、道歉、生日和恭喜。 |
| `basic-emotions` | 情绪大全 | 8 | 比默认六连更完整的基础情绪。 |
| `festival-memes` | 节日热梗 | 6 | 节日祝福和中文网络热梗。 |

常用命令：

```bash
pet-image-pack --list-templates
pet-image-pack --dry-run --breed "Shiba Inu" --template office-worker
pet-image-pack -i pet.png --template greetings -o ./pet-greetings/
pet-image-pack -i pet.png --expressions "开心,摸鱼,发薪日,破防" -o ./custom-pack/
```

维护表情库或主题模板时，先编辑 Markdown 源文件，再刷新随包 JSON 镜像：

```bash
npm run sync:data
npm run sync:data:check
```

### 表情包输出限制

`gpt-image-2` 当前不支持 transparent（透明）背景。表情包输出是方形反应图/聊天贴纸画面，并非可直接上传到微信、Telegram、LINE 或 WhatsApp 的透明贴纸文件；联系表始终为 PNG。

## 内容结构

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
        ├── emoji-library.md      # 精选表情素材库（权威源）
        ├── emoji-templates.md    # 主题预设包（权威源）
        ├── cats/ dogs/ rabbits/ birds/ exotic/
        └── examples/
```

图库包含 30 条结构化提示词，覆盖 5 类宠物和 8 种当前风格。每条都是独立 Markdown 模板，包含元数据、JSON 提示词字段、变体和避坑说明。

## 开发与校验

```bash
npm run sync:data:check
npm run validate
python3 -m unittest discover -s tests -v
python3 skills/pet-image-skill/scripts/generate.py --help
python3 skills/pet-image-skill/scripts/pack.py --help
npm run pack:dry-run
npm run package:dry-run
```

公开发布前，验证完整视觉图库：

```bash
npm run validate:examples
npm run examples:list-missing
```

只有 30 条 prompt 全部拥有真实随包示例图、且不再包含 `preview pending` 标记时，`validate:examples` 才会通过。`examples:list-missing` 应输出 `0 missing examples`。

## 参与贡献

欢迎贡献：

- 新的品种准确提示词模板
- 新的表情项和主题表情包模板
- 已生成的示例图
- 宠物参考图编辑工作流
- CLI 改进和 smoke test

见 [CONTRIBUTING.zh.md](CONTRIBUTING.zh.md) / [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

[Apache-2.0](LICENSE) © naughly-cat
