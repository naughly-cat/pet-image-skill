#!/usr/bin/env node
/*
 * check-mode.js — pet-image-skill 运行模式探测
 *
 * pet-image-skill 定位为「宠物图片生成/编辑 skill」：优先使用内置
 * pet-image CLI launcher；没有本地 Key 或用户偏好宿主工具时，退回宿主出图或纯提示词。
 * 本脚本探测环境并输出推荐运行模式，避免在错误环境强行出图而报错。
 *
 * 三种模式（参考 ConardLi/garden-skills 的三模式设计，按本 skill 定位裁剪）：
 *   - Mode A (local-render):  用户提供 OPENAI_API_KEY。
 *                              → 调用 scripts/generate.py 或 pet-image CLI。
 *                              ENABLE_LOCAL_RENDER=1 仅表示显式偏好本地渲染。
 *   - Mode B (host-delegate): 宿主自带图像工具（如 ChatGPT/Cursor/claude.ai）。
 *                              → 推荐主路径：交宿主出图，skill 只负责生成高质量 prompt。
 *   - Mode C (advisor-only):  无 API Key 且宿主无图像工具（纯对话/CLI 环境）。
 *                              → 只输出结构化 prompt，不假装出图成功，让用户去外部工具执行。
 *
 * 用法：
 *   node scripts/check-mode.js            # 人类可读输出
 *   node scripts/check-mode.js --json     # 程序消费的 JSON
 *
 * 探测优先级（多级回退）：CLI flag > process.env > <cwd>/.env > ~/.gateway.env
 */
'use strict';

const fs = require('fs');
const path = require('path');
const os = require('os');

// ---------- 环境变量多级回退 ----------
function loadEnvFile(filePath) {
  let out = {};
  try {
    const txt = fs.readFileSync(filePath, 'utf8');
    for (const line of txt.split(/\r?\n/)) {
      const t = line.trim();
      if (!t || t.startsWith('#')) continue;
      const eq = t.indexOf('=');
      if (eq === -1) continue;
      const k = t.slice(0, eq).trim();
      let v = t.slice(eq + 1).trim();
      if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
        v = v.slice(1, -1);
      }
      out[k] = v;
    }
  } catch (_) { /* 文件不存在则忽略 */ }
  return out;
}

function resolveEnv(cliFlags) {
  const candidates = [
    path.join(process.cwd(), '.env'),
    path.join(process.cwd(), '.gateway.env'),
    path.join(os.homedir(), '.gateway.env'),
  ];
  const merged = {};
  for (const f of candidates) Object.assign(merged, loadEnvFile(f));
  // 进程环境变量优先于文件
  for (const k of Object.keys(process.env)) merged[k] = process.env[k];
  // CLI flag 最高优先
  if (cliFlags) Object.assign(merged, cliFlags);
  return merged;
}

// ---------- 模式判定 ----------
// cliFlags 已解析的 { ENABLE_LOCAL_RENDER, OPENAI_API_KEY }
function detectMode(env) {
  const enableLocal = String(env.ENABLE_LOCAL_RENDER || env.ENABLE_GARDEN_IMAGEGEN || '').trim();
  const apiKey = String(env.OPENAI_API_KEY || '').trim();
  const hasKey = apiKey.length > 0 && apiKey.toLowerCase() !== 'none';

  // Mode A：有 Key 即可通过内置 CLI 本地渲染；开关仅表示用户显式偏好本地渲染。
  if (hasKey) {
    const enabled = /^(1|true|yes|on)$/i.test(enableLocal);
    return { mode: 'A', name: enabled ? 'local-render' : 'local-render-available', hasKey: true, enabled };
  }
  // Mode A?：开了开关但没 Key → 提示需要 Key
  if (/^(1|true|yes|on)$/i.test(enableLocal)) {
    return { mode: 'A?', name: 'local-render-missing-key', hasKey: false, enabled: true };
  }
  // 默认：Mode B（宿主出图，skill 主路径）/ C（无宿主则纯顾问）
  // B 和 C 的区别取决于宿主是否有图像工具，脚本无法自动探测宿主能力，
  // 交由 SKILL.md 引导 Agent 自行判断，默认推荐 B。
  return { mode: 'B-or-C', name: 'host-delegate-or-advisor', hasKey, enabled: false };
}

function recommendation(result) {
  switch (result.mode) {
    case 'A':
      return result.enabled
        ? {
            title: 'Mode A · 本地渲染就绪',
            detail: '已检测到 OPENAI_API_KEY 且显式启用本地渲染。可调用 python3 scripts/generate.py 或 pet-image CLI 直接生成/编辑宠物图片。',
          }
        : {
            title: 'Mode A · 本地渲染可用',
            detail: '已检测到 OPENAI_API_KEY。可直接调用 python3 scripts/generate.py 或 pet-image CLI；如果你更想交给宿主图像工具，也可以使用 Mode B。',
          };
    case 'A?':
      return {
        title: 'Mode A? · 缺少 API Key',
        detail: '已启用本地渲染（ENABLE_LOCAL_RENDER=1），但未检测到 OPENAI_API_KEY。请在 .env / 环境变量中配置 OPENAI_API_KEY，或改用 Mode B（交宿主出图）。',
      };
    case 'B-or-C':
    default:
      return {
        title: 'Mode B/C · 宿主出图 或 纯顾问',
        detail: '未检测到 API Key。若宿主有图像工具（ChatGPT/Cursor/claude.ai）用 Mode B 交宿主出图；若无图像工具，用 Mode C 只输出高质量 prompt，让用户去外部工具执行，绝不假装出图成功。',
      };
  }
}

// ---------- CLI ----------
function parseArgs(argv) {
  const flags = {};
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--json') flags.json = true;
    else if (a === '--help' || a === '-h') flags.help = true;
    else if (a.startsWith('--enable-local-render')) {
      flags.ENABLE_LOCAL_RENDER = a.split('=')[1] || '1';
    } else if (a.startsWith('--api-key')) {
      flags.OPENAI_API_KEY = a.split('=')[1] || '';
    }
  }
  return flags;
}

function main() {
  const cli = parseArgs(process.argv);
  if (cli.help) {
    process.stdout.write([
      '用法: node scripts/check-mode.js [--json] [--enable-local-render[=1]] [--api-key=...]',
      '',
      '探测当前运行模式：',
      '  A   本地渲染可用（OPENAI_API_KEY 已配置）',
      '  A?  启用本地渲染但缺 API Key',
      '  B   宿主出图（推荐，skill 主路径）',
      '  C   纯顾问（只输出 prompt，不假装出图）',
      '',
    ].join('\n'));
    return;
  }

  const env = resolveEnv(cli);
  const result = detectMode(env);
  const rec = recommendation(result);

  if (cli.json) {
    process.stdout.write(JSON.stringify({
      mode: result.mode,
      name: result.name,
      has_key: result.hasKey,
      local_render_enabled: result.enabled,
      recommendation: rec.title,
      detail: rec.detail,
    }, null, 2) + '\n');
  } else {
    const lines = [
      'pet-image-skill · 运行模式探测',
      '══════════════════════════════',
      `Mode:            ${result.mode} (${result.name})`,
      `OPENAI_API_KEY:  ${result.hasKey ? '已配置' : '未配置'}`,
      `本地渲染:        ${result.enabled ? '已启用' : '未启用'}`,
      '',
      `推荐: ${rec.title}`,
      rec.detail,
      '',
    ];
    process.stdout.write(lines.join('\n'));
  }
}

main();
