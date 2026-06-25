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

// ---------- emoji library / templates 校验 ----------
const EMOJI_LIBRARY_MD = path.join(REF_DIR, 'emoji-library.md');
const EMOJI_TEMPLATES_MD = path.join(REF_DIR, 'emoji-templates.md');
const PACKAGE_DATA_DIR = path.join(SKILL_DIR, '..', '..', 'src', 'pet_image_cli', 'data');
const ID_SLUG_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const EMOTION_SLUG_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const MAX_CAPTION_CHARS = 8;

function readJsonBlock(mdPath) {
  const md = fs.readFileSync(mdPath, 'utf8');
  const m = md.match(/```json\r?\n([\s\S]*?)\r?\n```/);
  if (!m) throw new Error(`no \`\`\`json\`\`\` block in ${path.basename(mdPath)}`);
  return JSON.parse(m[1]);
}

function readMirrorJson(name, errors) {
  const p = path.join(PACKAGE_DATA_DIR, `${name}.json`);
  if (!fs.existsSync(p)) {
    errors.push(`[${name}] 缺少 packaged mirror: src/pet_image_cli/data/${name}.json（运行 npm run sync:data）`);
    return null;
  }
  try {
    return JSON.parse(fs.readFileSync(p, 'utf8'));
  } catch (e) {
    errors.push(`[${name}] packaged mirror JSON 解析失败: ${e.message}`);
    return null;
  }
}

function validateEmojiLibrary(errors) {
  if (!fs.existsSync(EMOJI_LIBRARY_MD)) return; // optional feature
  let data;
  try {
    data = readJsonBlock(EMOJI_LIBRARY_MD);
  } catch (e) {
    errors.push(`[emoji-library.md] ${e.message}`);
    return;
  }
  if (data.version !== 1) {
    errors.push('[emoji-library.md] version 必须为 1');
  }
  const exprs = Array.isArray(data.expressions) ? data.expressions : null;
  if (!exprs) {
    errors.push('[emoji-library.md] expressions 必须是数组');
    return new Set();
  }
  if (!exprs.length) {
    errors.push('[emoji-library.md] expressions 为空');
  }
  const seen = new Set();
  exprs.forEach((ex, i) => {
    const where = `emoji-library.md#expressions[${i}]`;
    if (!ex || typeof ex !== 'object' || Array.isArray(ex)) {
      errors.push(`[${where}] 必须是对象`);
      return;
    }
    for (const k of ['name', 'emotion', 'face']) {
      if (typeof ex[k] !== 'string' || !ex[k].trim()) {
        errors.push(`[${where}] ${k} 缺失或为空`);
      }
    }
    if (typeof ex.name === 'string' && ex.name !== ex.name.trim()) {
      errors.push(`[${where}] name 不得包含首尾空白`);
    }
    if (typeof ex.emotion === 'string' && !EMOTION_SLUG_RE.test(ex.emotion)) {
      errors.push(`[${where}] emotion "${ex.emotion}" 不是合法 ASCII slug`);
    }
    if (typeof ex.face === 'string' && ex.face.trim().length < 20) {
      errors.push(`[${where}] face 太短，需提供可复用的精修表情/肢体描述`);
    }
    if (!('text' in ex)) {
      errors.push(`[${where}] 缺少 text 键（可空但必须存在）`);
    } else if (typeof ex.text !== 'string') {
      errors.push(`[${where}] text 必须是字符串`);
    } else if ([...ex.text].length > MAX_CAPTION_CHARS) {
      errors.push(`[${where}] text 建议不超过 ${MAX_CAPTION_CHARS} 个字符，实际 ${[...ex.text].length}`);
    }
    if (ex.name) {
      if (seen.has(ex.name)) errors.push(`[${where}] 重复的 name "${ex.name}"`);
      seen.add(ex.name);
    }
  });

  // mirror consistency
  const mirror = readMirrorJson('emoji-library', errors);
  if (mirror && JSON.stringify(mirror) !== JSON.stringify(data)) {
    errors.push('[emoji-library] src/pet_image_cli/data/emoji-library.json 与 references/emoji-library.md 不一致（运行 npm run sync:data）');
  }
  return seen;
}

function validateEmojiTemplates(errors, libraryNames) {
  if (!fs.existsSync(EMOJI_TEMPLATES_MD)) return; // optional feature
  let data;
  try {
    data = readJsonBlock(EMOJI_TEMPLATES_MD);
  } catch (e) {
    errors.push(`[emoji-templates.md] ${e.message}`);
    return;
  }
  if (data.version !== 1) {
    errors.push('[emoji-templates.md] version 必须为 1');
  }
  const templates = Array.isArray(data.templates) ? data.templates : null;
  if (!templates) {
    errors.push('[emoji-templates.md] templates 必须是数组');
    return;
  }
  if (!templates.length) {
    errors.push('[emoji-templates.md] templates 为空');
  }
  const seenIds = new Set();
  const seenNames = new Set();
  const known = libraryNames || new Set();
  if (!libraryNames || !known.size) {
    errors.push('[emoji-templates.md] 存在模板时必须同时提供非空 emoji-library.md');
  }
  templates.forEach((t, i) => {
    const where = `emoji-templates.md#templates[${i}]`;
    if (!t || typeof t !== 'object' || Array.isArray(t)) {
      errors.push(`[${where}] 必须是对象`);
      return;
    }
    for (const k of ['id', 'name', 'description']) {
      if (typeof t[k] !== 'string' || !t[k].trim()) {
        errors.push(`[${where}] ${k} 缺失或为空`);
      }
    }
    if (t.id && !ID_SLUG_RE.test(t.id)) {
      errors.push(`[${where}] id "${t.id}" 不是合法 ASCII slug`);
    }
    if (t.id) {
      if (seenIds.has(t.id)) errors.push(`[${where}] 重复的 id "${t.id}"`);
      seenIds.add(t.id);
    }
    if (t.name) {
      if (seenNames.has(t.name)) errors.push(`[${where}] 重复的 name "${t.name}"`);
      seenNames.add(t.name);
    }
    if (!Array.isArray(t.expressions) || t.expressions.length < 1 || t.expressions.length > 16) {
      errors.push(`[${where}] expressions 长度应为 1-16`);
    } else {
      // 引用完整性：每个表达式名必须在素材库存在
      const seenRefs = new Set();
      for (const name of t.expressions) {
        if (typeof name !== 'string' || !name.trim()) {
          errors.push(`[${where}] expressions 只能包含非空字符串`);
          continue;
        }
        if (seenRefs.has(name)) {
          errors.push(`[${where}] 模板 "${t.id || '?'}" 重复引用表情 "${name}"`);
        }
        seenRefs.add(name);
        if (!known.has(name)) {
          errors.push(`[${where}] 模板 "${t.id || '?'}" 引用了未知表情 "${name}"`);
        }
      }
    }
  });

  // mirror consistency
  const mirror = readMirrorJson('emoji-templates', errors);
  if (mirror && JSON.stringify(mirror) !== JSON.stringify(data)) {
    errors.push('[emoji-templates] src/pet_image_cli/data/emoji-templates.json 与 references/emoji-templates.md 不一致（运行 npm run sync:data）');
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

  // Emoji library / template presets (optional feature, validated when present).
  const libraryNames = validateEmojiLibrary(errors);
  validateEmojiTemplates(errors, libraryNames);

  if (errors.length) {
    console.error(`\n✗ 校验失败：${errors.length} 个错误\n`);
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
