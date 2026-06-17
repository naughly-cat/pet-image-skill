#!/usr/bin/env node
/*
 * sync-example-metadata.js — sync prompt Image fields and gallery example status.
 *
 * Source of truth: docs/generate-examples-tasks.json.
 * Only marks an entry as available when the expected image file exists.
 */
'use strict';

const fs = require('fs');
const path = require('path');

const SKILL_DIR = path.resolve(__dirname, '..');
const PACKAGE_DIR = path.resolve(SKILL_DIR, '..', '..');
const TASKS_FILE = path.join(PACKAGE_DIR, 'docs', 'generate-examples-tasks.json');
const REF_DIR = path.join(SKILL_DIR, 'references');

function readTasks() {
  return JSON.parse(fs.readFileSync(TASKS_FILE, 'utf8')).tasks;
}

function findTemplate(species, id) {
  const no = String(id).padStart(2, '0');
  const dir = path.join(REF_DIR, species);
  const file = fs.readdirSync(dir).find((name) => name.startsWith(`no${no}-`) && name.endsWith('.md'));
  if (!file) throw new Error(`Template not found for ${species}/no${no}`);
  return path.join(dir, file);
}

function updateTemplate(task) {
  const template = findTemplate(task.species, task.id);
  const no = String(task.id).padStart(2, '0');
  const relImage = `references/examples/${task.species}/no${no}.png`;
  const imageExists = fs.existsSync(path.join(SKILL_DIR, relImage));
  let markdown = fs.readFileSync(template, 'utf8');

  const replacement = imageExists
    ? `- Image: \`${relImage}\``
    : `- Image: \`${relImage}\` _(preview pending)_`;

  markdown = markdown.replace(/^- Image:\s+`[^`]+`(?:\s+_\(preview pending\)_)?/m, replacement);
  fs.writeFileSync(template, markdown);
  return imageExists;
}

function updateGallery(tasks, statusById) {
  const galleryPath = path.join(REF_DIR, 'gallery.md');
  let gallery = fs.readFileSync(galleryPath, 'utf8');
  for (const task of tasks) {
    const no = String(task.id);
    const status = statusById.get(task.id) ? 'yes' : 'pending';
    const rowRe = new RegExp(`^(\\| ${no} \\|[^\\n]*\\| )(yes|pending)( \\|)$`, 'm');
    gallery = gallery.replace(rowRe, `$1${status}$3`);
  }
  fs.writeFileSync(galleryPath, gallery);
}

function updateReadmeCounts() {
  const examplesDir = path.join(REF_DIR, 'examples');
  const count = fs.readdirSync(examplesDir, { recursive: true })
    .filter((name) => /\.(png|jpe?g|webp)$/i.test(String(name))).length;
  for (const file of [path.join(PACKAGE_DIR, 'README.md'), path.join(PACKAGE_DIR, 'README.zh.md')]) {
    let text = fs.readFileSync(file, 'utf8');
    text = text.replace(/badge\/Examples-\d+-/g, `badge/Examples-${count}-`);
    text = text.replace(/badge\/示例图-\d+-/g, `badge/示例图-${count}-`);
    text = text.replace(/\d+ example images are bundled now; entries without a generated result remain marked `preview pending`\./, `${count} example images are bundled now.`);
    text = text.replace(/当前已随包附带 \d+ 张示例图；尚未生成成品的条目继续标记为 `preview pending`。/, `当前已随包附带 ${count} 张示例图。`);
    fs.writeFileSync(file, text);
  }
}

function main() {
  const tasks = readTasks();
  const statusById = new Map();
  for (const task of tasks) {
    statusById.set(task.id, updateTemplate(task));
  }
  updateGallery(tasks, statusById);
  updateReadmeCounts();

  const ready = [...statusById.values()].filter(Boolean).length;
  console.log(`✓ synced example metadata: ${ready}/${tasks.length} images available`);
  if (ready < tasks.length) process.exitCode = 1;
}

main();
