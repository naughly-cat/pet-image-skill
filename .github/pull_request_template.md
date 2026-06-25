## What this PR adds/changes / 此 PR 新增及改动

Please check all that apply / 请勾选所有适用的选项：
- [ ] 🐾 New prompt (species/breed/style) / 新提示词（物种/品种/风格）
- [ ] 🎯 Marker accuracy fix / 品种特征修正
- [ ] 🖼️ Example image attached / 附带示例图
- [ ] 🛠️ Doc / tooling improvement / 文档或工具链改进
- [ ] 🧪 CLI / launcher change / CLI 或启动器改动

## Checklist / 检查清单

Please review and confirm / 请核对并确认：
- [ ] Run `npm run validate` and it passes with 0 errors / 运行 `npm run validate` 且无错误通过
- [ ] Run `npm run sync:data:check` if emoji library/templates changed / 如果改动表情素材库或模板，运行 `npm run sync:data:check`
- [ ] Run `python3 -m unittest discover -s tests -v` if CLI behavior changed / 如果改动 CLI 行为，运行 Python 单元测试
- [ ] Run `python3 skills/pet-image-skill/scripts/generate.py --dry-run -p "a Shiba Inu avatar" --preset avatar --breed "Shiba Inu"` if launcher behavior changed / 如果改动启动器，运行 dry-run smoke test
- [ ] Updated the prompt count in `references/gallery.md` (if adding new prompts) / 如果新增了提示词，已在 `references/gallery.md` 中更新计数
- [ ] Breed markers verified against `references/pet-breeds.md` or a reliable source / 品种特征已对照 `references/pet-breeds.md` 或可靠来源核实
- [ ] All new prompt files follow the structured JSON template in `references/craft.md` / 所有新提示词文件都遵循 `references/craft.md` 中的结构化 JSON 模板

## Description & Context / 描述与上下文

Provide details about the change (why was it done, what does it improve, test prompt outcomes, etc.) / 请提供有关此更改的详细信息（为什么做此更改、它改进了什么、测试提示词的生成结果等）：
