#!/usr/bin/env node
/*
 * sync-emoji-data.js — mirror the emoji library / templates into the installed package.
 *
 * Source of truth: skills/pet-image-skill/references/emoji-{library,templates}.md
 * (the ```json``` blocks inside them).
 * Mirror target:   src/pet_image_cli/data/emoji-{library,templates}.json
 *
 * The references/*.md are the human-editable source; the src/data/*.json ship with
 * the pip/uvx-installed package so pack.py can read them via importlib.resources at
 * runtime regardless of the working directory. This script keeps them in sync.
 *
 * Modes:
 *   node sync-emoji-data.js            # write the mirrors (default)
 *   node sync-emoji-data.js --check    # exit non-zero if mirrors are stale (CI guard)
 *
 * Exit code: 0 ok / 1 error or stale.
 */
'use strict';

const fs = require('fs');
const path = require('path');

const SKILL_DIR = path.resolve(__dirname, '..');
const PACKAGE_DIR = path.resolve(SKILL_DIR, '..', '..');
const REF_DIR = path.join(SKILL_DIR, 'references');
const DATA_DIR = path.join(PACKAGE_DIR, 'src', 'pet_image_cli', 'data');

const PAIRS = [
  { source: 'emoji-library.md', target: 'emoji-library.json' },
  { source: 'emoji-templates.md', target: 'emoji-templates.json' },
];

// Extract the first ```json fenced block from a Markdown file.
function extractJsonBlock(markdown) {
  const m = markdown.match(/```json\n([\s\S]*?)\n```/);
  if (!m) throw new Error('no ```json``` fenced block found');
  return m[1].trim();
}

function readMirror(sourceName) {
  const md = fs.readFileSync(path.join(REF_DIR, sourceName), 'utf8');
  const block = extractJsonBlock(md);
  // Parse + re-serialize so the mirror is canonical (stable key order, 2-space indent).
  const obj = JSON.parse(block);
  return JSON.stringify(obj, null, 2) + '\n';
}

function main() {
  const check = process.argv.slice(2).includes('--check');
  if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true });

  let stale = false;
  for (const { source, target } of PAIRS) {
    const canonical = readMirror(source);
    const targetPath = path.join(DATA_DIR, target);
    if (check) {
      const existing = fs.existsSync(targetPath) ? fs.readFileSync(targetPath, 'utf8') : null;
      if (existing !== canonical) {
        console.error(`✗ ${target} is out of sync with references/${source} (run \`npm run sync:data\`)`);
        stale = true;
      }
    } else {
      fs.writeFileSync(targetPath, canonical);
      console.log(`✓ synced references/${source} → src/pet_image_cli/data/${target}`);
    }
  }

  if (stale) process.exit(1);
  if (!check) console.log('✓ emoji data mirrors are up to date');
}

main();
