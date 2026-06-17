#!/usr/bin/env node
/*
 * validate-prompts.js — pet-image-skill prompt 质量校验
 *
 * 校验所有 prompt 是否符合 craft.md § Output contract 定义的结构化 JSON schema。
 * 用于 CI：PR 改动 prompt 时自动校验，不合格则非零退出阻断合并。
 *
 * 校验规则：
 *   1. 每条 prompt 的 ```json 块必须合法 JSON
 *   2. 必须含全部 11 个字段键（值可空）：subject/markers/pose/anatomy_guard/
 *      action/scene/lens/lighting/style/mood/palette
 *   3. markers 必须是数组，长度 2-6
 *   4. style 不得为空
 *   5. 写实类风格（style 含 realistic/photograph/studio）→ anatomy_guard 不得为空
 *   6. subject 不得为空
 *
 * 用法：
 *   node scripts/validate-prompts.js            # 自动校验当前目录化结构，必要时回退旧 gallery-*.md
 *   node scripts/validate-prompts.js --dir      # 强制校验目录化后的单模板文件
 *   node scripts/validate-prompts.js --legacy   # 强制校验旧 gallery-*.md 文件
 *   node scripts/validate-prompts.js --quiet    # 只在出错时输出
 *
 * 退出码：0 通过，1 有错误
 */
'use strict';

const fs = require('fs');
const path = require('path');

const SKILL_DIR = path.resolve(__dirname, '..');
const REF_DIR = path.join(SKILL_DIR, 'references');

// craft.md § Output contract 定义的 11 个字段
const REQUIRED_FIELDS = [
  'subject', 'markers', 'pose', 'anatomy_guard', 'action',
  'scene', 'lens', 'lighting', 'style', 'mood', 'palette',
];

// 写实风格判定关键词（注意：单独的 "studio" 会误判 stylized 3D studio，故用更精确短语）
const REALISTIC_KEYWORDS = ['realistic', 'photograph', 'pet photography', 'studio portrait', 'studio pet photography', 'wildlife photography', 'outdoor pet photography', 'professional studio'];

// ---------- 读取 prompt（支持两种数据源）----------
function readPromptsFromGalleryFiles() {
  // 旧结构：references/gallery-<species>.md，每文件多条 ```json 块
  const files = fs.readdirSync(REF_DIR)
    .filter(f => /^gallery-\w+\.md$/.test(f));
  const items = [];
  for (const f of files) {
    const md = fs.readFileSync(path.join(REF_DIR, f), 'utf8');
    const re = /```json\n([\s\S]*?)\n```/g;
    let m, i = 0;
    while ((m = re.exec(md))) {
      i++;
      items.push({ source: `${f}#${i}`, jsonText: m[1].trim() });
    }
  }
  return items;
}

function readPromptsFromDirectory() {
  // 重组后结构：references/<species>/*.md，每文件一条 ```json 块
  const speciesDirs = fs.readdirSync(REF_DIR)
    .filter(d => fs.statSync(path.join(REF_DIR, d)).isDirectory());
  const items = [];
  for (const d of speciesDirs) {
    const files = fs.readdirSync(path.join(REF_DIR, d))
      .filter(f => f.endsWith('.md'));
    for (const f of files) {
      const md = fs.readFileSync(path.join(REF_DIR, d, f), 'utf8');
      const m = md.match(/```json\n([\s\S]*?)\n```/);
      if (m) items.push({ source: `${d}/${f}`, jsonText: m[1].trim() });
    }
  }
  return items;
}

// ---------- 校验单条 ----------
function validate(item, errors) {
  const { source, jsonText } = item;

  // 1. JSON 合法性
  let obj;
  try {
    obj = JSON.parse(jsonText);
  } catch (e) {
    errors.push(`[${source}] JSON 解析失败: ${e.message}`);
    return;
  }

  // 2. 必填字段键存在
  const missing = REQUIRED_FIELDS.filter(k => !(k in obj));
  if (missing.length) {
    errors.push(`[${source}] 缺少字段键: ${missing.join(', ')}`);
  }

  // 3. markers 数组 2-6 项（核心品种特征 2-4 项，可含配饰等附加特征，上限 6）
  if (Array.isArray(obj.markers)) {
    if (obj.markers.length < 2 || obj.markers.length > 6) {
      errors.push(`[${source}] markers 长度应为 2-6，实际 ${obj.markers.length}`);
    }
    for (const m of obj.markers) {
      if (typeof m !== 'string' || !m.trim()) {
        errors.push(`[${source}] markers 含非字符串或空值`);
      }
    }
  } else if ('markers' in obj) {
    errors.push(`[${source}] markers 必须是数组`);
  }

  // 4. style 不得为空
  if (!String(obj.style || '').trim()) {
    errors.push(`[${source}] style 不得为空`);
  }

  // 5. 写实风格必带 anatomy_guard
  const style = String(obj.style || '').toLowerCase();
  const isRealistic = REALISTIC_KEYWORDS.some(k => style.includes(k));
  if (isRealistic && !String(obj.anatomy_guard || '').trim()) {
    errors.push(`[${source}] 写实风格(style="${obj.style}")的 anatomy_guard 不得为空`);
  }

  // 6. subject 不得为空
  if (!String(obj.subject || '').trim()) {
    errors.push(`[${source}] subject 不得为空`);
  }
}

// ---------- 主流程 ----------
function main() {
  const args = process.argv.slice(2);
  const forceDir = args.includes('--dir');
  const forceLegacy = args.includes('--legacy');
  const quiet = args.includes('--quiet');

  if (!fs.existsSync(REF_DIR)) {
    console.error(`✗ references 目录不存在: ${REF_DIR}`);
    process.exit(1);
  }

  let items = [];
  if (forceLegacy) {
    items = readPromptsFromGalleryFiles();
  } else if (forceDir) {
    items = readPromptsFromDirectory();
  } else {
    items = readPromptsFromDirectory();
    if (!items.length) items = readPromptsFromGalleryFiles();
  }
  if (!items.length) {
    console.error('✗ 未找到任何 prompt，请检查数据源');
    process.exit(1);
  }

  const errors = [];
  for (const it of items) validate(it, errors);

  if (errors.length) {
    console.error(`\n✗ 校验失败：${errors.length} 个错误（共 ${items.length} 条 prompt）\n`);
    for (const e of errors) console.error('  ' + e);
    console.error('');
    process.exit(1);
  }

  if (!quiet) {
    console.log(`✓ 全部 ${items.length} 条 prompt 校验通过`);
  }
  process.exit(0);
}

main();
