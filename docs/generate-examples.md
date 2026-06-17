# 示例图批量生成任务

为 pet-image-skill 的 30 条 prompt 批量生成示例图，用 Gemini 图像生成 API（Nano Banana）跑。

## 你需要准备

1. **Gemini API Key** —— 在 [Google AI Studio](https://aistudio.google.com/apikey) 免费申请
2. **Node.js 18+** + 安装 SDK：
   ```bash
   npm install @google/genai
   ```

## 怎么跑

### 方式一：用我写好的脚本（推荐）

```bash
# 1. 配置 API Key
export GEMINI_API_KEY="你的key"

# 2. 跑脚本（推荐只补缺失图片）
node docs/generate-examples.gemini.js --missing

# 查看当前缺失清单（不需要 API Key）
node docs/generate-examples.gemini.js --list-missing

# 或强制生成全部 30 张（会覆盖已有 noNN.png）
node docs/generate-examples.gemini.js

# 或只生成某个物种
node docs/generate-examples.gemini.js --species cats --missing

# 或指定模型 / 分辨率
node docs/generate-examples.gemini.js --missing --model gemini-3.1-flash-image --size 2K
```

图片会保存到 `skills/pet-image-skill/references/examples/<species>/no<NN>.png`。

脚本生成成功后会自动执行：

```bash
node skills/pet-image-skill/scripts/sync-example-metadata.js
```

它会把模板里的 `Image` 字段、`references/gallery.md` 的 Example 状态、README 示例数量同步到真实文件状态。若你只想生成图片不回填，添加 `--no-sync`。

### 方式二：手动 / 用别的工具

读 [`docs/generate-examples-tasks.json`](generate-examples-tasks.json)，每条任务的字段：

| 字段 | 含义 |
|---|---|
| `id` | 编号 1-30 |
| `species` / `species_zh` | 物种（cats/猫 等） |
| `title` | 模板标题 |
| `breed` | 品种 |
| `style` / `scene` | 风格 / 用途 |
| `size` | 尺寸类型（square/portrait/tall/landscape） |
| `aspect_ratio` | 建议画幅（1:1 / 3:4 / 9:16 / 4:3） |
| `prompt` | **完整生成指令**（直接喂给图像 API） |
| `output` | 输出路径（相对仓库根） |

## 命名规范（重要）

文件名**必须**是 `no<NN>.png`（如 `no01.png`、`no13.png`），与模板编号一一对应。改名会导致同步脚本对不上。

## 模型选择

| 模型 | 适用 | 说明 |
|---|---|---|
| `gemini-3.1-flash-image` | **推荐** | Nano Banana 2，性价比最佳，支持 2K |
| `gemini-2.5-flash-image` | 省钱 | Nano Banana，更快更便宜，1024px |
| `gemini-3-pro-image` | 最高质量 | Nano Banana Pro，专业级，最贵 |

宠物写实建议用 `gemini-3.1-flash-image` + `2K`，毛发/眼色细节更好。

## 画幅映射

| size 字段 | aspect_ratio | 用途 |
|---|---|---|
| `square` | 1:1 | 头像 / 表情包 / 社交 |
| `portrait` | 3:4 | 肖像 / 贺卡 |
| `tall` | 9:16 | 手机壁纸 |
| `landscape` | 4:3 | 壁纸 / 横版 |

## 跑完之后

1. **检查图片**：肉眼确认品种特征准确（眼色、毛色、体型）、无解剖错误（多余腿/畸形）
2. **回填到模板**：把模板里的 `- Image: references/examples/.../noNN.png _(preview pending)_` 改成实际路径
3. **同步示例图元数据**：
   ```bash
   node skills/pet-image-skill/scripts/sync-example-metadata.js
   ```
4. **校验 30/30 示例图**：
   ```bash
   npm run validate:examples
   ```
5. **提交**：示例图 + 更新后的模板一起 commit

## 成本估算

- 30 张图，`gemini-3.1-flash-image` 2K 分辨率
- 每张约 1680 tokens（图像输出）+ 输入 tokens
- 总成本约 $0.5-1（按当前定价），具体看 [Gemini pricing](https://ai.google.dev/pricing)

## 故障排查

- **`quota exceeded`**：免费额度有限，等额度刷新或升级计费
- **品种不准**：在 prompt 末尾强化 markers，或换 `gemini-3-pro-image`
- **解剖错误**：写实类 prompt 已含 anatomy_guard，若仍出错可追加 "exactly four legs, no extra limbs"
