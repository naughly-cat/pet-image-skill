# Security Policy / 安全策略

## English Version

### Supported Versions
We support the following versions with security updates:

| Version | Supported |
| --- | --- |
| 1.1.x | :white_check_mark: Yes |
| 1.0.x | :white_check_mark: Yes |
| < 1.0.0 | :x: No |

### Reporting a Vulnerability
If you discover a security vulnerability in this project, please report it to us by:
1. Opening a private GitHub Security Advisory when the repository is public.
2. If advisories are unavailable, opening a GitHub Issue with the prefix `[SECURITY]` in the title and avoiding sensitive exploit details.

Our response timeline:
* **Acknowledgment**: Within 48 hours.
* **Fix Plan**: Within 7 days.

### Important Note on API Keys and Images
This project ships **NO API keys**. The local CLI reads `OPENAI_API_KEY` from your environment or `.env` files only when you render without `--dry-run`. Successful render/edit calls send the final prompt and any reference images you pass with `-i` / `-m` to the configured OpenAI image endpoint and may incur API charges. The CLI never prints secret values.

---

## 中文版 (Chinese Version)

### 支持的版本
我们为以下版本提供安全更新支持：

| 版本 | 是否支持 |
| --- | --- |
| 1.1.x | :white_check_mark: 是 |
| 1.0.x | :white_check_mark: 是 |
| < 1.0.0 | :x: 否 |

### 报告安全漏洞
如果您在本项目中发现安全漏洞，请通过以下方式向我们报告：
1. 仓库公开后，优先创建私有 GitHub Security Advisory。
2. 如果无法使用 Advisory，请开 GitHub Issue，并在标题中加上 `[SECURITY]` 前缀；不要在公开 Issue 中披露敏感利用细节。

我们的响应时间线：
* **确认收到**：48 小时以内。
* **修复方案**：7 天以内。

### 关于 API Key 与图片的重要说明
本项目**不包含任何 API 密钥**。本地 CLI 只有在不使用 `--dry-run` 且你显式提供 `OPENAI_API_KEY` 时才会渲染图片。成功的生成/编辑请求会把最终提示词，以及你通过 `-i` / `-m` 传入的参考图或遮罩，发送到配置的 OpenAI 图像端点，并可能产生 API 费用。CLI 不会打印密钥值。
