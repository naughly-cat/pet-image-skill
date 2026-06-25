# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/). Versioning follows [Semantic Versioning](https://semver.org/).
Prompt content additions/changes = MINOR; breaking schema changes = MAJOR.

本项目遵循 [Keep a Changelog](https://keepachangelog.com/) 风格，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。
对 prompt 内容的增删/改动记 MINOR；对字段 schema 的破坏性变更记 MAJOR。

## [Unreleased]

### Added
- Added emoji pack **template presets** and an **expression library**: `--template <id-or-name>` generates a curated themed pack (职场打工人 / 社交问候 / 情绪大全 / 节日热梗) in one step, and `--list-templates` prints the available presets. Library names now resolve to polished face/body recipes instead of the generic fallback.
  新增表情包**主题预设**与**表情素材库**：`--template <id或名称>` 一键生成精选主题包（职场打工人 / 社交问候 / 情绪大全 / 节日热梗），`--list-templates` 列出全部预设；素材库中的表情名现可解析为精修的表情描述，不再退化为通用兜底。
- Added `references/emoji-library.md` and `references/emoji-templates.md` as the editable single source of truth, mirrored into the installed package via `npm run sync:data` and enforced in sync by `npm run validate`.
  新增 `references/emoji-library.md` 与 `references/emoji-templates.md` 作为可编辑权威源，通过 `npm run sync:data` 同步进安装包，并由 `npm run validate` 强制保持一致。

## [1.1.0] - 2026-06-24

### Added
- Added the installable `pet-image-pack` CLI for 1–16 identity-consistent emoji pack / reaction images, per-expression failure isolation, and a PNG contact sheet.
  新增可安装的 `pet-image-pack` CLI，可基于同一宠物身份生成 1–16 张表情包/反应图，支持单张失败隔离与 PNG 联系表。
- Added strict pack preflight validation for identity sources, square GPT Image 2 sizes, image signatures, file size, expression count, and output containment.
  新增严格的表情包预检：身份来源、方形 GPT Image 2 尺寸、图片魔数、文件大小、表情数量及输出目录边界。
- Added wheel, extracted npm package, Pillow contact-sheet, launcher, and release-metadata CI coverage.
  新增 wheel、npm 解包、Pillow 联系表、启动器及发布元数据 CI 覆盖。
- Added `pet-image` Python CLI for local GPT Image 2 generation/editing, including `--dry-run`, reference images (`-i`), masks (`-m`), and pet presets (`avatar`, `sticker`, `wallpaper`, `memorial`, `card`, `social`, `portrait`).
  新增 `pet-image` Python CLI，支持本地 GPT Image 2 生成/编辑、`--dry-run`、参考图（`-i`）、遮罩（`-m`）和宠物预设（头像、贴纸、壁纸、纪念画、贺卡、社交图、肖像）。
- Added `skills/pet-image-skill/scripts/generate.py` launcher so copied skill folders can still run the shared CLI backend.
  新增 skill 内 `generate.py` 启动器，让单独复制的 skill 文件夹也能调用共享 CLI 后端。
- Added `references/workflows.md` for pet-photo avatar, sticker, wallpaper, memorial, and inpainting workflows.
  新增 `references/workflows.md`，覆盖宠物照片转头像、贴纸、壁纸、纪念画和局部重绘工作流。
- Added Python CLI unit tests.
  新增 Python CLI 单元测试。
- Added a README showcase with 6 representative rendered pet examples.
  README 新增 6 张代表作效果展示。
- Added 30 bundled example images under `references/examples/<species>/`, completing the visual gallery.
  新增 30 张随包示例图，完整补齐视觉图库。
- Added a full routing table to `references/gallery.md`.
  `references/gallery.md` 新增完整路由表。

### Changed
- Changed the project license to Apache-2.0 across LICENSE, package metadata, plugin metadata, README, and contribution docs.
  将项目开源协议调整为 Apache-2.0，并同步 LICENSE、包元数据、插件元数据、README 与贡献文档。
- Repositioned the skill from prompt-only host delegation to CLI-first rendering with host-delegate and advisor-only fallbacks.
  将 Skill 定位从纯提示词/宿主出图升级为 CLI 优先、本地渲染、宿主兜底和纯顾问回退。
- Updated README / README.zh quick start around pet photo to avatar/sticker/wallpaper/memorial workflows.
  更新 README / README.zh，突出宠物照片转头像、贴纸、壁纸和纪念画。
- Reworked README / README.zh first-view presentation with a 30-image gallery mosaic and complete species galleries.
  重做 README / README.zh 的 GitHub 首屏展示，加入 30 图拼图和完整物种图库。
- Expanded validation workflow guidance to include CLI smoke tests and package dry-run.
  扩展验证流程，加入 CLI smoke test 与打包 dry-run。
- Marked multi-agent compatibility more honestly as verified / documented / host-dependent instead of blanket "fully supported".
  将多 Agent 兼容性从笼统“完整支持”改为已验证 / 已记录 / 依赖宿主能力。
- Corrected public style count from 9 to 8 current prompt styles.
  将公开风格数从 9 修正为当前实际 8 种。
- Replaced brand / artist-style prompt wording with descriptive visual language.
  将品牌 / 艺术家式风格词替换为描述性视觉语言。
- Completed `agents/openai.yaml` with interface metadata and default prompt.
  补全 `agents/openai.yaml` 的界面元数据与默认提示。
- `scripts/validate-prompts.js` now rejects empty `style` fields.
  `scripts/validate-prompts.js` 新增 `style` 非空校验。

### Fixed
- Replaced stale upstream `wuyoscar/GPT-Image2-Skill` repository links in public metadata with the project-owned `naughly-cat/pet-image-skill` URL.
  将公开元数据里遗留的上游 `wuyoscar/GPT-Image2-Skill` 链接替换为项目自己的 `naughly-cat/pet-image-skill` 地址。
- Filled missing `style` fields for No.8 Shiba Inu, No.10 Husky, and No.20 Eagle Owl.
  补齐 No.8 柴犬、No.10 哈士奇、No.20 雕鸮的 `style` 字段。

## [1.0.0] - 2026-06-16

### Added
- `scripts/check-mode.js`: detect render mode (A local-render / B host-delegate / C advisor-only), supports `--json` and `.env` / `~/.gateway.env` multi-level fallback.
  新增运行模式探测脚本，支持 `--json` 与多级 `.env` 回退。
- `scripts/validate-prompts.js`: CI validation for all prompt structured JSON (field completeness / markers length / realistic style requires anatomy_guard).
  新增 CI 校验脚本（字段完整性 / markers 长度 / 写实风格必带 anatomy_guard）。
- `manifest.json`: declares version / category / compat (7 compatible agents) and other skill metadata.
  新增 skill 元数据声明。
- `CONTRIBUTING.md` / `CONTRIBUTING.zh.md`: contribution guide (how to add prompts, field spec, PR template).
  新增贡献指南（双语）。
- `CODE_OF_CONDUCT.md`: Contributor Covenant Code of Conduct.
  新增行为准则。
- `SECURITY.md`: security policy.
  新增安全策略。
- `package.json`: project metadata and npm scripts.
  新增项目元数据与 npm scripts。
- `AGENTS.md`: AI agent interaction rules.
  新增 AI Agent 交互规则。
- `.gitignore`.
- SKILL.md: added "Render modes" three-mode adaptive description and decision table.
  SKILL.md 增加三模式自适应说明与决策表。
- GitHub Issue templates (bug report, feature request, new prompt) and PR template.
  新增 GitHub Issue 模板与 PR 模板。

### Changed
- Prompts restructured from plain text (``` ```text ``` blocks) to **structured JSON** (``` ```json ``` blocks), fields aligned with `craft.md` § Output contract (subject / markers / pose / anatomy_guard / action / scene / lens / lighting / style / mood / palette).
  prompt 从纯文本重构为结构化 JSON，字段对齐 craft 契约。
- Prompts migrated from flat files (`gallery-<species>.md`) to directory structure (`references/<species>/no<NN>-<slug>.md`).
  prompt 从扁平文件迁移到目录结构。
- markers rule relaxed to 2–6 items (core breed features 2–4, may include accessories).
  markers 规则放宽为 2-6 项。
- Fixed No.28 Mechanical Butterfly markers (1 item → 3 items).
  修正 No.28 机械蝴蝶 markers。

## [0.1.0] - 2026-04-01

### Added
- Initial release: 5 species (cats / dogs / rabbits / birds / exotics) with 30 curated prompts.
  初始版本：5 物种共 30 条精选 prompt。
- `references/` documentation: gallery / craft / pet-breeds.
  references 下的 gallery / craft / pet-breeds 文档。
- Companion showcase website (homepage / prompt library / style gallery / usage guide / AI skill gallery).
  配套展示网站。
