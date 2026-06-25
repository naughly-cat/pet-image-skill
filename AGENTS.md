# AI Agent Instruction Manual (AGENTS.md)

Welcome, AI Agent! This file contains specific rules, instructions, and context for AI coding assistants (like Claude, Cursor, ChatGPT, etc.) working on or with this project. Please read this file carefully before performing any code operations or modifications.

## 🐾 Project Overview
`pet-image-skill` is a pet-focused prompt library and runbook. It generates breed-accurate, anatomy-safe, and highly structured JSON prompts for pets and animals across 8 current styles, plus consistent multi-expression emoji packs.

## ⚠️ Core Operating Rules

1. **Gallery-First Approach**:
   When a user asks to generate a pet image, DO NOT write a prompt from scratch. Always search the pet gallery (`references/`) first. Locate the directory matching the species (e.g. `references/cats/`), and load the closest template file `no<NN>-<slug>.md`.

2. **Never Load All Species at Once**:
   Do not read all species or all prompt files into your context window. Only load the specific species directory or files relevant to the user's request to conserve tokens and keep the context clean.

3. **Respect Render Modes**:
   Determine and respect the active render mode (A, B, or C) as defined in `SKILL.md`. Use `node skills/pet-image-skill/scripts/check-mode.js` to probe the environment. Never pretend an image was generated if in advisor-only mode (Mode C).

## 📂 File Structure Guide
* `skills/pet-image-skill/SKILL.md`: Main operating runbook and render mode description.
* `skills/pet-image-skill/references/`:
  * `gallery.md`: Main routing index for all breeds and styles.
  * `craft.md`: Prompt creation schema and validation criteria.
  * `pet-breeds.md`: Reference list of breed-accurate physical markers.
  * `{cats,dogs,rabbits,birds,exotic}/`: Subdirectories containing individual prompt template files.
* `skills/pet-image-skill/scripts/`: Tooling and launchers (`generate.py`, `pack.py`, `check-mode.js`, `validate-prompts.js`).

## ✏️ Modifying or Adding Prompts

### When Adding a New Prompt:
1. Make sure to choose the correct directory: `references/{cats,dogs,rabbits,birds,exotic}/`.
2. Follow the standard structured JSON prompt format specified in `references/craft.md` § Output contract.
3. Every prompt must contain between **2 and 6** signature breed markers from `references/pet-breeds.md` or a reliable breed standard.
4. Set an appropriate `anatomy_guard` (mandatory for realistic style prompts).
5. Always run `npm run validate` to verify the schema before committing.

### When Modifying an Existing Prompt:
1. **Preserve metadata**: Do not delete or overwrite tags, titles, or authors in the frontmatter.
2. Maintain breed-accurate physical markers (keep count within 2–6 items).
3. Do not change files from the structured JSON layout back to plain text.

## 🧪 Testing and Validation
Before committing or submitting a PR:
1. Run the prompt validation suite:
   ```bash
   npm run validate
   ```
2. Ensure there are 0 errors reported by the validator.
