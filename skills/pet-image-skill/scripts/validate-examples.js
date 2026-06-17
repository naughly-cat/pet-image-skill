#!/usr/bin/env node
/*
 * validate-examples.js — ensure every prompt template has a real bundled example image.
 *
 * Checks:
 *   1. All references/<species>/no*.md files contain an Image metadata line.
 *   2. Image paths point to references/examples/<species>/noNN.<ext>.
 *   3. Referenced image files exist.
 *   4. Template/gallery/README files do not contain preview-pending markers.
 */
'use strict';

const fs = require('fs');
const path = require('path');

const SKILL_DIR = path.resolve(__dirname, '..');
const PACKAGE_DIR = path.resolve(SKILL_DIR, '..', '..');
const REF_DIR = path.join(SKILL_DIR, 'references');
const SPECIES = ['cats', 'dogs', 'rabbits', 'birds', 'exotic'];
const IMAGE_EXTS = new Set(['.png', '.jpg', '.jpeg', '.webp']);

function listPromptFiles() {
  const out = [];
  for (const species of SPECIES) {
    const dir = path.join(REF_DIR, species);
    for (const file of fs.readdirSync(dir).filter((name) => /^no\d+-.+\.md$/.test(name)).sort()) {
      out.push({ species, file, fullPath: path.join(dir, file) });
    }
  }
  return out;
}

function extractNumber(file) {
  const match = file.match(/^no(\d+)-/);
  return match ? match[1] : '';
}

function imageLineFrom(markdown) {
  const match = markdown.match(/^- Image:\s+`([^`]+)`(?:.*)$/m);
  return match ? match[1] : '';
}

function validateTemplate(item, errors) {
  const markdown = fs.readFileSync(item.fullPath, 'utf8');
  const no = extractNumber(item.file);
  const source = `${item.species}/${item.file}`;
  const imagePath = imageLineFrom(markdown);

  if (!imagePath) {
    errors.push(`[${source}] missing Image metadata line`);
    return;
  }

  if (/preview pending|pending/i.test(markdown)) {
    errors.push(`[${source}] still contains preview-pending wording`);
  }

  const expectedPrefix = `references/examples/${item.species}/no${no}`;
  const parsed = path.parse(imagePath);
  if (!imagePath.startsWith(expectedPrefix) || !IMAGE_EXTS.has(parsed.ext.toLowerCase())) {
    errors.push(`[${source}] Image path should be ${expectedPrefix}.<png|jpg|jpeg|webp>, got ${imagePath}`);
  }

  const absolute = path.join(SKILL_DIR, imagePath);
  if (!fs.existsSync(absolute)) {
    errors.push(`[${source}] Image file does not exist: ${imagePath}`);
    return;
  }

  const stat = fs.statSync(absolute);
  if (stat.size < 1024) {
    errors.push(`[${source}] Image file is suspiciously small: ${imagePath} (${stat.size} bytes)`);
  }
}

function validateNoPending(errors) {
  const files = [
    path.join(REF_DIR, 'gallery.md'),
  ];
  for (const file of files) {
    const text = fs.readFileSync(file, 'utf8');
    if (/preview pending|\|\s*pending\s*\|/i.test(text)) {
      errors.push(`[${path.relative(PACKAGE_DIR, file)}] still contains pending example markers`);
    }
  }
}

function main() {
  const promptFiles = listPromptFiles();
  const errors = [];

  for (const item of promptFiles) validateTemplate(item, errors);
  validateNoPending(errors);

  if (promptFiles.length !== 30) {
    errors.push(`expected 30 prompt templates, found ${promptFiles.length}`);
  }

  if (errors.length) {
    console.error(`\n✗ 示例图校验失败：${errors.length} 个错误\n`);
    for (const error of errors) console.error(`  ${error}`);
    console.error('');
    process.exit(1);
  }

  console.log(`✓ 全部 ${promptFiles.length} 条 prompt 都有真实示例图`);
}

main();
