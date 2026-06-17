#!/usr/bin/env node
/*
 * generate-examples.gemini.js — 用 Gemini 图像生成 API 为 pet-image-skill 批量出示例图
 *
 * 用法：
 *   export GEMINI_API_KEY="你的key"
 *   npm install @google/genai
 *   node docs/generate-examples.gemini.js --missing            # 只生成缺失图片（推荐）
 *   node docs/generate-examples.gemini.js                      # 生成全部 30 张
 *   node docs/generate-examples.gemini.js --species cats       # 只生成猫
 *   node docs/generate-examples.gemini.js --model gemini-3.1-flash-image --size 2K
 *
 * 输出：skills/pet-image-skill/references/examples/<species>/no<NN>.png
 *
 * 注意：本脚本读取 docs/generate-examples-tasks.json。
 *       默认生成后会自动回填模板的 Image 字段。
 */
'use strict';

const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const TASKS_FILE = path.join(ROOT, 'docs', 'generate-examples-tasks.json');
const SYNC_SCRIPT = path.join(ROOT, 'skills', 'pet-image-skill', 'scripts', 'sync-example-metadata.js');

// ---------- CLI 参数 ----------
function parseArgs() {
  const args = { species: null, model: 'gemini-3.1-flash-image', size: '2K', missing: false, noSync: false, listMissing: false };
  const argv = process.argv.slice(2);
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--species') args.species = argv[++i];
    else if (argv[i] === '--model') args.model = argv[++i];
    else if (argv[i] === '--size') args.size = argv[++i];
    else if (argv[i] === '--missing') args.missing = true;
    else if (argv[i] === '--list-missing') args.listMissing = true;
    else if (argv[i] === '--no-sync') args.noSync = true;
    else if (argv[i] === '--help' || argv[i] === '-h') args.help = true;
  }
  return args;
}

function usage() {
  console.log(`
用法: node docs/generate-examples.gemini.js [选项]

选项:
  --species <cats|dogs|rabbits|birds|exotic>   只生成指定物种（默认全部）
  --missing                                    只生成当前缺失的 noNN.png
  --list-missing                               只列出缺失图片，不需要 GEMINI_API_KEY
  --model   <model-id>                          Gemini 模型（默认 gemini-3.1-flash-image）
  --size    <1024|2K>                           分辨率（默认 2K）
  --no-sync                                     生成后不自动回填模板 Image 字段

环境变量:
  GEMINI_API_KEY   必填，在 https://aistudio.google.com/apikey 申请

示例:
  export GEMINI_API_KEY="xxx"
  node docs/generate-examples.gemini.js --missing --size 2K
  node docs/generate-examples.gemini.js --species cats --missing
`);
}

function isMissing(task) {
  return !fs.existsSync(path.join(ROOT, task.output));
}

// ---------- 睡眠 ----------
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

// ---------- 生成单张 ----------
async function generateOne(ai, task, model, size) {
  const promptText = `${task.prompt}

Aspect ratio: ${task.aspect_ratio}. High quality, detailed.`;

  const response = await ai.models.generateContent({
    model,
    contents: promptText,
    config: {
      responseModalities: ['TEXT', 'IMAGE'],
      ...(size === '2K' ? { imageSize: '2K' } : {}),
    },
  });

  // 从响应里找 image part
  const parts = response?.candidates?.[0]?.content?.parts || [];
  const imagePart = parts.find(p => p.inlineData || p.inline_data);
  if (!imagePart) {
    throw new Error('响应中未找到图像数据（可能被安全过滤或额度不足）');
  }
  const inline = imagePart.inlineData || imagePart.inline_data;
  const base64 = inline.data;
  const buffer = Buffer.from(base64, 'base64');

  // 写文件
  const outPath = path.join(ROOT, task.output);
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, buffer);
  return outPath;
}

// ---------- 主流程 ----------
async function main() {
  const args = parseArgs();
  if (args.help) { usage(); return; }

  const tasksData = JSON.parse(fs.readFileSync(TASKS_FILE, 'utf8'));
  let tasks = tasksData.tasks;
  if (args.species) tasks = tasks.filter(t => t.species === args.species);
  const missingTasks = tasks.filter(isMissing);
  if (args.listMissing) {
    if (!missingTasks.length) {
      console.log('✅ 示例图已补齐：0 张缺失。');
      return;
    }
    for (const t of missingTasks) {
      console.log(`no${String(t.id).padStart(2, '0')} ${t.species} | ${t.title} | ${t.output}`);
    }
    process.exit(1);
  }
  if (args.missing) tasks = missingTasks;

  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) {
    console.error('❌ 未设置 GEMINI_API_KEY 环境变量');
    console.error('   申请: https://aistudio.google.com/apikey');
    console.error('   设置: export GEMINI_API_KEY="你的key"');
    console.error('   查看缺失清单: node docs/generate-examples.gemini.js --list-missing');
    process.exit(1);
  }

  let GoogleGenAI;
  try {
    ({ GoogleGenAI } = require('@google/genai'));
  } catch (e) {
    console.error('❌ 未安装 @google/genai');
    console.error('   运行: npm install @google/genai');
    process.exit(1);
  }

  console.log(`\n🎨 pet-image-skill 示例图批量生成`);
  console.log(`   模型: ${args.model}  分辨率: ${args.size}  任务: ${tasks.length} 张\n`);
  if (!tasks.length) {
    console.log('✅ 没有需要生成的图片。');
    if (!args.noSync) spawnSync(process.execPath, [SYNC_SCRIPT], { cwd: ROOT, stdio: 'inherit' });
    return;
  }

  const ai = new GoogleGenAI({ apiKey });

  let ok = 0, fail = 0;
  const failed = [];
  for (let i = 0; i < tasks.length; i++) {
    const t = tasks[i];
    const noStr = String(t.id).padStart(2, '0');
    process.stdout.write(`[${i + 1}/${tasks.length}] no${noStr} ${t.species_zh}·${t.title} ... `);
    try {
      const out = await generateOne(ai, t, args.model, args.size);
      console.log(`✅ ${path.relative(ROOT, out)}`);
      ok++;
    } catch (e) {
      console.log(`❌ ${e.message}`);
      fail++;
      failed.push({ id: t.id, title: t.title, error: e.message });
    }
    // 限流保护：每张间隔 1.5s
    if (i < tasks.length - 1) await sleep(1500);
  }

  console.log(`\n📊 完成：${ok} 成功 / ${fail} 失败（共 ${tasks.length}）`);
  if (failed.length) {
    console.log('\n失败清单（可重跑）:');
    for (const f of failed) console.log(`  no${String(f.id).padStart(2,'0')} ${f.title} — ${f.error}`);
    console.log(`\n重跑失败项: node docs/generate-examples.gemini.js --species <物种> （重跑该物种即可覆盖）`);
    process.exit(1);
  }

  if (!args.noSync) {
    console.log('\n🔄 回填模板 Image 字段和 gallery 状态...');
    const sync = spawnSync(process.execPath, [SYNC_SCRIPT], { cwd: ROOT, stdio: 'inherit' });
    if (sync.status !== 0) process.exit(sync.status || 1);
  }
}

main().catch(e => {
  console.error('\n💥 未捕获错误:', e.message);
  process.exit(1);
});
