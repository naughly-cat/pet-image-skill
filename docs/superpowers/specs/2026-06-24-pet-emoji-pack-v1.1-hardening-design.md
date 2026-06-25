# Pet Emoji Pack v1.1 Hardening — Design Spec

- **Date:** 2026-06-24
- **Status:** Approved
- **Branch:** `feature/emoji-pack`
- **Release target:** `1.1.0`

## 1. Objective

Turn the current emoji-pack implementation into a safe, independently installable,
tested public feature. The release must work from a repository checkout, an installed
Python wheel, and a copied/npm-distributed Agent Skill without requiring users to
understand the repository layout.

The release remains an image pack generator: N square reaction images of one pet plus
an optional PNG contact sheet. It does not claim native WeChat/Telegram export or
transparent output because `gpt-image-2` does not currently support transparent
backgrounds.

## 2. Success Criteria

1. `pet-image-pack --help` and `pet-image-pack --dry-run` work after installing the
   Python project.
2. `scripts/pack.py --dry-run` works from both a repository checkout and an extracted
   npm/Agent Skill package by resolving or delegating to the installed backend.
3. User-controlled expression names cannot create files outside the selected output
   directory.
4. Invalid reference images, identity-less requests, invalid/non-square sizes, empty
   expression sets, and packs larger than 16 expressions fail before creating output
   directories or calling the API.
5. PNG, JPEG, and WebP outputs use matching file extensions; existing files are never
   overwritten, including contact sheets.
6. A default installation includes Pillow, so the default `--sheet` behavior works.
7. Tests execute the real contact-sheet path with valid fixture images and no resource
   warnings.
8. Python unit tests, prompt validation, example validation, package dry-runs, wheel
   inspection, and extracted-package smoke tests all pass in CI.
9. Public metadata and bilingual documentation describe the feature consistently at
   version `1.1.0`.

## 3. Chosen Architecture

Use a package-first design with a thin Agent Skill launcher.

| Component | Path | Responsibility |
|---|---|---|
| Pack core | `src/pet_image_cli/pack.py` | Parsing, validation, prompts, anchor generation, expression orchestration, contact sheet, reporting, exit codes. |
| Skill launcher | `skills/pet-image-skill/scripts/pack.py` | Resolve repo-local/imported backend, installed `pet-image-pack`, or transient `uvx` fallback. |
| Shared image backend | `src/pet_image_cli/cli.py` | OpenAI calls, size rules, safe output writing, URL downloads, shared image validation helpers. |
| Unit tests | `tests/test_pack.py` | Core behavior and regression coverage without network calls. |
| Launcher/package tests | `tests/test_pack_launcher.py` | Delegation argument boundaries and isolated install behavior. |

`pyproject.toml` exposes:

```toml
[project.scripts]
pet-image = "pet_image_cli.cli:main"
pet-image-pack = "pet_image_cli.pack:main"
```

The launcher follows the same resolution order as `generate.py`:

1. Repository-local `src/pet_image_cli`.
2. Installed `pet_image_cli.pack`.
3. Installed `pet-image-pack` executable.
4. `uvx --from git+https://github.com/naughly-cat/pet-image-skill pet-image-pack`.

The pack core never shells out and never duplicates OpenAI API plumbing.

## 4. CLI Contract

The existing public flags remain compatible:

```text
pet-image-pack [-i IMAGE] [--breed BREED] [--markers MARKERS]
               [--expressions NAMES] [-o OUT_DIR]
               [--size SIZE] [--quality QUALITY]
               [--format {png,jpeg,webp}]
               [--sheet | --no-sheet] [--dry-run]
```

Behavioral rules:

- Exactly one identity path is required: an existing `--image`, or a non-empty
  `--breed`. `--markers` alone is insufficient.
- `--expressions` defaults to the curated six-expression recipe.
- Custom expressions remain supported but receive safe filenames and generic prompt
  wording. An empty comma list is rejected.
- Packs contain 1–16 expressions.
- Pack images must be square. Accepted shortcuts are `square`, `1k`, and `2k`; a
  literal size is accepted only when width equals height and satisfies the shared GPT
  Image 2 constraints.
- `--dry-run` performs all validation and prints the complete plan but does not create
  directories, write files, or call the API.
- Validation errors return exit code 2. Operational or partial-generation failures
  return exit code 1. Full success returns 0.

## 5. Input and Output Safety

### Reference images

Before an API call, the CLI verifies that the reference path:

- is a regular file;
- has a supported `.png`, `.jpg`, `.jpeg`, or `.webp` suffix;
- is no larger than 50 MiB;
- has recognizable image magic bytes matching a supported encoding.

This prevents accidental upload of arbitrary local files when the command is driven by
an agent.

### Output names

Expression display names never enter paths directly. A dedicated filename slug helper:

- removes path separators and reserved/control characters;
- preserves useful Unicode letters and digits;
- has a bounded length;
- falls back to `expression` when empty.

Every candidate output path is resolved and checked to be within `out_dir` before it is
written. `unique_path` is applied to expression images, generated anchors, and contact
sheets. Re-running into the same directory cannot overwrite prior results.

### Format consistency

Generated anchors and expression files use the requested extension. Contact sheets are
always PNG and are documented as such. Pillow opens input tiles with context managers,
normalizes them to RGB, and closes all file handles before saving.

## 6. Prompt and Identity Behavior

All expression prompts preserve the same anchor identity while allowing the requested
expression, pose, and caption to change. The identity clause must not say “change only
the emotion” because several recipes also change pose and add text.

The prompt includes:

- identity preservation: markings, face, coat, ears, eyes, proportions;
- the selected breed when provided;
- one character only, centered with safe margins and no cropping;
- the expression's English mood and face/body recipe;
- the optional short caption with legibility guidance;
- chibi sticker/reaction-image styling;
- anatomy and duplicate-character guards.

The auto-generated anchor shows one neutral, full-body pet on a plain background so
tail, coat pattern, limbs, and proportions are visible for later poses.

## 7. Runtime Flow and Error Handling

```text
parse arguments
  -> validate all local inputs and resolved size
  -> print plan and exit when dry-run
  -> create a collision-safe output directory
  -> use reference image or generate anchor
  -> generate expressions sequentially with immediate progress output
  -> isolate per-expression API/write failures
  -> build collision-safe PNG contact sheet when requested
  -> print success/partial-failure summary and return the matching exit code
```

Generation stays sequential in v1.1. Bounded concurrency, resume manifests, and
provider-specific rate-limit handling are deferred because they add operational
complexity and are not required for a reliable first public release.

Top-level expected errors are converted to concise `error:` messages without Python
tracebacks. Unexpected exceptions remain visible in tests but are not presented as a
normal user-facing failure mode.

## 8. Dependencies and Packaging

- Raise the OpenAI dependency to the tested SDK floor that supports the parameters used
  by `gpt-image-2`; for this release the floor is `openai>=2.43,<3`.
- Add `Pillow>=10` as a normal dependency because contact-sheet generation is enabled by
  default and is part of the advertised deliverable.
- Keep `python-dotenv>=1.0`.
- Include the core pack module in the wheel through the existing `src` package layout.
- Keep the npm package skill-focused; its launcher uses the installed or transient
  Python backend instead of expecting `src/` inside the npm archive.
- Rename the existing npm package dry-run script to `package:dry-run` and reserve
  `pack:dry-run` for the emoji-pack command.

Version `1.1.0` is synchronized across `pyproject.toml`, `package.json`,
`manifest.json`, and `.claude-plugin/plugin.json`.

## 9. Tests and CI

### Unit tests

Add regression tests for:

- safe slugs and output containment;
- missing/non-image/oversized references;
- identity requirement;
- empty, oversized, and custom expression lists;
- valid and invalid square sizes;
- dry-run side-effect freedom;
- JPEG/WebP anchor extensions;
- no-clobber anchors, expressions, and contact sheets;
- concise CLI errors and exit codes;
- valid Pillow contact-sheet composition with exact dimensions;
- all image handles closed without `ResourceWarning`;
- launcher resolution and `--` argument forwarding.

Tests continue to mock network calls, but use real small PNG fixtures for Pillow paths.

### CI

The workflow installs the project before tests and runs:

```bash
python -m pip install -e .
npm run validate
npm run validate:examples
python -m unittest discover -s tests -v
python skills/pet-image-skill/scripts/generate.py --dry-run ...
python skills/pet-image-skill/scripts/pack.py --dry-run --breed "Shiba Inu" ...
npm run package:dry-run
python -m pip wheel . --no-deps ...
```

An isolated npm archive smoke test extracts the package and verifies that the pack
launcher reaches a supplied installed backend instead of importing a missing repo-local
module. CI never calls the paid OpenAI API.

## 10. Skill and Public Documentation

- Update the SKILL frontmatter description with `emoji pack`, `reaction stickers`,
  `chat stickers`, and `表情包` triggers while keeping it focused on when to load.
- Add an explicit emoji-pack execution branch and preferred `pet-image-pack` command.
- Make `references/emoji-pack.md` mirror the complete default recipe, including caption
  text, validation limits, output semantics, and Mode A/B/C behavior.
- Update `README.md` and `README.zh.md` with a quick-start example, feature row,
  installation command, limitations, and project tree.
- Add the release to `CHANGELOG.md` and update plugin/package descriptions and keywords.
- Describe outputs as reaction images/chat-sticker artwork, not transparent ready-to-
  upload stickers.

## 11. Non-goals for v1.1

- Native WeChat, Telegram, LINE, or WhatsApp export.
- Transparent background generation or automatic background removal.
- Animated stickers.
- Concurrent API calls.
- Automatic retry, resume manifests, or cost estimation.
- A new structured custom-expression recipe file format.
- Paid end-to-end API rendering in CI.

These can be evaluated for v1.2 after the installation and generation telemetry from
the public v1.1 workflow is understood.
