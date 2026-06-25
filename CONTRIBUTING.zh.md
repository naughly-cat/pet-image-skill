# 参与贡献 pet-image-skill

感谢你有兴趣改进 pet-image-skill！本 skill 是社区驱动的宠物提示词库——每一条准确、品种正确的 prompt 都让它变得更好。

## 常见贡献方式

- 🐾 **新增 prompt**：覆盖尚未包含的 物种 / 品种 / 风格 组合
- 🎨 **补充示例图**：为现有 prompt 附上示例图（价值很高，详见下文）
- 🐛 **修正不准确的 marker**（眼色错、耳型错等）
- 🌐 **改进文档 / 翻译**
- 🛠️ **改进工具链**（sync 脚本、校验器、网站）

## 开始之前

1. 阅读 [`skills/pet-image-skill/SKILL.md`](skills/pet-image-skill/SKILL.md)，了解工作流与三种运行模式。
2. 阅读 [`skills/pet-image-skill/references/craft.md`](skills/pet-image-skill/references/craft.md)——它定义了 **Output contract**（每条 prompt 必须遵守的 11 字段 JSON schema）。
3. 浏览几条现有 prompt，熟悉结构。

## 如何新增一条 prompt

每条 prompt 是一个**结构化 JSON 对象**，含 11 个字段（空值留 `""` / `[]`）：

| 字段 | 要求 |
|---|---|
| `subject` | **必填，非空。** 物种 + 品种主体。 |
| `markers` | **必填，数组 2–6 项。** 品种标志特征（核心 2-4，可含配饰）。 |
| `pose` | 构图 / 姿势。 |
| `anatomy_guard` | **写实风格必填非空**（style 含 `realistic` / `photograph` / `pet photography` 等）。防止多余腿、面部畸形。 |
| `action` | 动作 / 表情。无则 `""`。 |
| `scene` | 场景 / 季节 / 时间。 |
| `lens` | 镜头 / 景深。非摄影风格留 `""`。 |
| `lighting` | 光源 / 光质。 |
| `style` | 渲染 / 画风。 |
| `mood` | 无则 `""`。 |
| `palette` | 无则 `""`。 |

### 步骤

1. 选对物种目录：`references/{cats,dogs,rabbits,birds,exotic}/`。
2. 在物种目录下新建模板文件 `no<NN>-<slug>.md`，照现有条目格式，含 `Metadata` / `Tags` / ```` ```json ```` 块 / `Variants`。
3. 更新 `references/gallery.md` 里的计数。
4. **附示例图**（可选但鼓励）：用该 prompt 生成图，存到 `references/examples/<species>/no<N>.png`（目录不存在时先创建），并在条目里引用。
5. 本地跑校验器：
   ```bash
   npm run sync:data:check
   npm run validate
   ```
   必须 0 错误通过。
6. 如果你修改了 `references/emoji-library.md` 或 `references/emoji-templates.md`，刷新并检查随包数据镜像：
   ```bash
   npm run sync:data
   npm run sync:data:check
   ```
7. 如果你新增或更新示例图，同步并校验示例图元数据：
   ```bash
   npm run sync:examples
   npm run validate:examples
   ```
   `validate:examples` 是严格校验：每条 prompt 都必须指向 `references/examples/<species>/noNN.png` 下真实存在的随包图片，且不能再出现 `preview pending`。
8. 用下方模板提 PR。

## 示例图规范

示例图让宠物提示词库值得信赖——它向用户精确展示某条 prompt 能产出什么。贡献示例图时：

- 用你贡献的**那条 prompt 原样**生成（不要用别的图）。
- 分辨率：正方形（1024×1024）或条目 `Metadata` size 指定的尺寸。
- 文件名：`no<N>.png`，对齐条目编号。
- 内容须 SFW、符合宠物主题。

## PR 模板

```
## 本 PR 增改了什么
- [ ] 新增 prompt（物种/品种/风格）
- [ ] marker 准确性修正
- [ ] 附示例图
- [ ] 文档 / 工具链改进

## Checklist
- [ ] `npm run validate` 通过
- [ ] 如果改动表情素材库/模板，`npm run sync:data:check` 通过
- [ ] 如果改动示例图，`npm run sync:examples` 和 `npm run validate:examples` 通过
- [ ] 条目编号与 gallery.md 计数已更新
- [ ] 品种 markers 已对照 references/pet-breeds.md 或可靠来源核实
```

## 风格与基调

- prompt 用**英文**（最适合 GPT Image 2）；metadata/tags 可双语。
- **品种准确**——不写泛泛的「一只猫」。写明品种 + 2-4 项标志特征。
- prompt 保持**宠物友好**：无暴力、无惊吓、不做恐怖谷式的拟人化。

## 反馈问题

提 issue 时附上：条目编号（或 prompt）、问题在哪、建议怎么修。附上问题出图的截图很有帮助。

## 许可

一旦贡献，即表示你同意你的贡献按项目的 [Apache License 2.0](LICENSE) 授权。

## 行为准则

本项目遵循 [Contributor Covenant 行为准则](CODE_OF_CONDUCT.md)。参与即表示你承诺遵守此准则。
