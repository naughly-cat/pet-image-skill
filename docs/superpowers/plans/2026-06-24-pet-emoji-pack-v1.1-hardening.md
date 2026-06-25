# Pet Emoji Pack v1.1 Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship the emoji-pack workflow as a safe, independently installable, fully tested `1.1.0` release.

**Architecture:** Move orchestration into `src/pet_image_cli/pack.py`, expose `pet-image-pack`, and reduce the skill-side `scripts/pack.py` to a backend-resolving launcher. Centralize validation and output safety in the package core, then verify both Python and npm distribution shapes without real API calls.

**Tech Stack:** Python 3.11+, `argparse`, OpenAI Python SDK 2.43+, Pillow 10+, `unittest`, Node/npm packaging, GitHub Actions.

---

## File Map

| Action | Path | Responsibility |
|---|---|---|
| Create | `src/pet_image_cli/pack.py` | Installable pack core and console entrypoint. |
| Replace | `skills/pet-image-skill/scripts/pack.py` | Thin local/installed/uvx launcher. |
| Modify | `src/pet_image_cli/cli.py` | Shared GPT Image 2 size and input-image validation. |
| Rewrite | `tests/test_pack.py` | Core validation, safety, orchestration, contact-sheet, and CLI tests. |
| Create | `tests/test_pack_launcher.py` | Launcher delegation tests. |
| Modify | `pyproject.toml` | Version, supported SDK, Pillow, `pet-image-pack` entrypoint. |
| Modify | `package.json` | Version and non-duplicated scripts. |
| Modify | `.github/workflows/validate-prompts.yml` | Install dependencies and smoke-test both launchers. |
| Modify | `skills/pet-image-skill/SKILL.md` | Trigger and execution routing. |
| Modify | `skills/pet-image-skill/references/emoji-pack.md` | Exact recipe and public behavior. |
| Modify | `README.md`, `README.zh.md`, `CHANGELOG.md` | Bilingual release docs. |
| Modify | `manifest.json`, `.claude-plugin/plugin.json`, `skills/pet-image-skill/agents/openai.yaml` | Version/discovery metadata. |

### Task 1: Package core and launcher boundary

**Files:**
- Create: `src/pet_image_cli/pack.py`
- Replace: `skills/pet-image-skill/scripts/pack.py`
- Create: `tests/test_pack_launcher.py`
- Modify: `tests/test_pack.py`
- Modify: `pyproject.toml`

- [ ] **Step 1: Write failing package/launcher tests**

Add tests that import `pet_image_cli.pack`, assert a `pet-image-pack` entrypoint exists in `pyproject.toml`, and verify launcher command construction inserts `--` before user arguments:

```python
class PackLauncherTests(unittest.TestCase):
    def test_delegate_inserts_argument_boundary(self):
        self.assertEqual(
            launcher.build_delegate_command(["pet-image-pack"], ["--size", "square"]),
            ["pet-image-pack", "--", "--size", "square"],
        )
```

- [ ] **Step 2: Verify RED**

Run:

```bash
python3 -m unittest tests.test_pack_launcher tests.test_pack -v
```

Expected: fail because `pet_image_cli.pack` and launcher helpers do not exist.

- [ ] **Step 3: Move the core and implement the launcher**

Move orchestration definitions from the skill script into `src/pet_image_cli/pack.py`. Replace the skill script with these public launcher units:

```python
REPO_URL = "git+https://github.com/naughly-cat/pet-image-skill"

def find_local_src(script_path: Path) -> Path | None:
    for parent in script_path.parents:
        if (parent / "src" / "pet_image_cli" / "pack.py").is_file():
            return parent / "src"
    return None

def build_delegate_command(base: list[str], user_args: list[str]) -> list[str]:
    return [*base, "--", *user_args]
```

Its `main()` imports `pet_image_cli.pack.main` when available, otherwise delegates to `pet-image-pack`, then to `uvx`/`uv tool run` using `REPO_URL`.

Add to `pyproject.toml`:

```toml
pet-image-pack = "pet_image_cli.pack:main"
```

- [ ] **Step 4: Verify GREEN**

Run the focused tests and both `--help` paths. Expected: pass and exit 0.

### Task 2: Validation and path safety

**Files:**
- Modify: `src/pet_image_cli/cli.py`
- Modify: `src/pet_image_cli/pack.py`
- Modify: `tests/test_cli.py`
- Modify: `tests/test_pack.py`

- [ ] **Step 1: Write failing validation regression tests**

Cover:

```python
self.assertEqual(pack.safe_filename_slug("foo/../../escaped"), "foo-escaped")
self.assertEqual(pack.validate_pack_args(pack.parse_pack_args([])), 2)
self.assertEqual(len(pack.parse_pack_args(["--expressions", ","]).expressions), 0)
```

Also assert missing, unsupported, magic-byte-mismatched, and >50 MiB reference images fail; 17 expressions fail; `banana`, portrait, and invalid GPT Image 2 literals fail; dry-run with invalid input creates no directory.

- [ ] **Step 2: Verify RED**

Run the focused validation test classes. Expected: current implementation accepts at least one invalid case or lacks the helper.

- [ ] **Step 3: Implement shared validators**

Add shared size parsing in `cli.py` that enforces max edge 3840, multiples of 16, ratio <= 3, and total pixels 655,360–8,294,400. Add supported image signature detection for PNG, JPEG, and WebP with a 50 MiB cap.

In `pack.py`, implement:

```python
MAX_EXPRESSIONS = 16

def safe_filename_slug(value: str, max_len: int = 48) -> str:
    cleaned = re.sub(r"[^\w\-]+", "-", value, flags=re.UNICODE)
    return cleaned.strip("-_")[:max_len] or "expression"

def ensure_within_directory(path: Path, directory: Path) -> Path:
    resolved = path.resolve()
    resolved.relative_to(directory.resolve())
    return resolved
```

`validate_pack_args()` requires `--image` or a non-empty `--breed`, validates 1–16 expressions, enforces square size, and validates the reference image. Call it before output-directory creation and before the dry-run branch.

- [ ] **Step 4: Verify GREEN**

Run all CLI and pack tests. Expected: validation tests pass, with no API calls for rejected requests.

### Task 3: Correct outputs, contact sheets, and errors

**Files:**
- Modify: `src/pet_image_cli/pack.py`
- Modify: `tests/test_pack.py`

- [ ] **Step 1: Write failing output tests**

Add tests proving:

- JPEG/WebP anchors use matching suffixes.
- A malicious/custom expression remains inside `out_dir`.
- Existing contact sheets are not overwritten.
- Dry-run produces no filesystem changes.
- Pillow receives valid fixture images and generates the exact grid dimensions.
- `Image.open()` produces no `ResourceWarning`.
- missing anchors and empty API responses produce concise errors without traceback.

- [ ] **Step 2: Verify RED**

Run the new output/contact-sheet tests. Expected: extension, no-clobber, dry-run, or Pillow assertions fail.

- [ ] **Step 3: Implement output and UX fixes**

Use the requested extension for the generated anchor, safe slugs for expression files, `ensure_within_directory` for every write, and `pet_cli.unique_path` for contact sheets. Open source tiles with a context manager:

```python
with Image.open(img_path) as source:
    tile_image = source.convert("RGB").resize((tile, tile))
```

Print `[index/total] expression` before each API call and print each result immediately. Catch expected `ValueError`, `FileNotFoundError`, and runtime request/write failures in `main()` and emit `error: ...` with exit 1 or 2.

Improve prompt clauses to allow expression/pose/caption changes, require one character, safe margins, no cropping, and no duplicate animals. Make the generated anchor neutral and full-body.

- [ ] **Step 4: Verify GREEN**

Run all Python tests under `PYTHONWARNINGS=error::ResourceWarning`. Expected: zero failures, skips, or warnings when Pillow is installed.

### Task 4: Dependency, packaging, and CI release gates

**Files:**
- Modify: `pyproject.toml`
- Modify: `package.json`
- Modify: `.github/workflows/validate-prompts.yml`
- Create or modify: `tests/test_pack_launcher.py`

- [ ] **Step 1: Add failing metadata/package assertions**

Parse TOML/JSON to assert version `1.1.0`, one `pack:dry-run`, one `package:dry-run`, dependencies `openai>=2.43,<3` and `Pillow>=10`, and both console scripts.

- [ ] **Step 2: Verify RED**

Run metadata tests. Expected: current version, dependencies, duplicate script, or missing entrypoint fails.

- [ ] **Step 3: Update packaging and CI**

Install the package in CI before tests, add pack dry-run, keep npm archive dry-run under `package:dry-run`, and build a wheel. Add an extracted npm archive smoke test that supplies a fake installed `pet-image-pack` executable and confirms argument forwarding without network access.

- [ ] **Step 4: Verify GREEN**

Run:

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
npm run pack:dry-run
npm run package:dry-run
python3 -m pip wheel . --no-deps -w /tmp/pet-image-wheel
```

Expected: every command exits 0 and the wheel contains `pet_image_cli/pack.py` plus both entrypoints.

### Task 5: Skill discovery and public documentation

**Files:**
- Modify: `skills/pet-image-skill/SKILL.md`
- Modify: `skills/pet-image-skill/references/emoji-pack.md`
- Modify: `README.md`
- Modify: `README.zh.md`
- Modify: `CHANGELOG.md`
- Modify: `manifest.json`
- Modify: `.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`
- Modify: `skills/pet-image-skill/agents/openai.yaml`

- [ ] **Step 1: Define failing discovery checks**

Use repository searches/metadata tests to require `emoji pack`, `chat stickers`, `reaction stickers`, and `表情包` in the SKILL trigger description; require the full six-row caption recipe; require `pet-image-pack` in both READMEs; and require synchronized `1.1.0` metadata.

- [ ] **Step 2: Verify RED**

Run the metadata/discovery tests. Expected: trigger, README, recipe, or version assertions fail.

- [ ] **Step 3: Update docs and metadata**

Document the installed CLI and skill launcher, both identity paths, validation limits, contact-sheet behavior, transparency limitation, Mode A/B/C routing, and no-paid-API dry-run. Keep the SKILL description under 1024 characters and focused on trigger conditions.

- [ ] **Step 4: Verify GREEN**

Run discovery/metadata tests and prompt/example validation. Expected: all pass with no stale `1.0.0` public metadata in active release files.

### Task 6: Full release verification

**Files:**
- Verify all modified files

- [ ] **Step 1: Run the complete local gate**

```bash
npm run validate
npm run validate:examples
npm run examples:list-missing
PYTHONWARNINGS=error::ResourceWarning python3 -m unittest discover -s tests -v
python3 skills/pet-image-skill/scripts/generate.py --help
python3 skills/pet-image-skill/scripts/pack.py --help
npm run cli:dry-run
npm run pack:dry-run
npm run package:dry-run
git diff --check
```

- [ ] **Step 2: Verify isolated distributions**

Build and inspect the wheel, extract the npm archive to a temporary directory, run the launcher smoke test with a fake backend, and confirm no generated artifacts remain in the working tree.

- [ ] **Step 3: Review the final diff against the design spec**

Confirm all nine success criteria are implemented and every deferred v1.2 feature remains out of scope.
