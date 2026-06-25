# Contributing to pet-image-skill

Thanks for your interest in improving pet-image-skill! This skill is a community-driven pet prompt library — every accurate, breed-correct prompt makes it better.

## Quick ways to contribute

- 🐾 **Add a new prompt** for a species/breed/style combo not yet covered
- 🎨 **Attach an example image** to an existing prompt (highly valued — see below)
- 🐛 **Fix an inaccurate marker** (wrong eye color, wrong ear shape, etc.)
- 🌐 **Improve docs / translations**
- 🛠️ **Improve the tooling** (sync script, validators, website)

## Before you start

1. Read [`skills/pet-image-skill/SKILL.md`](skills/pet-image-skill/SKILL.md) to understand the operating loop and three render modes.
2. Read [`skills/pet-image-skill/references/craft.md`](skills/pet-image-skill/references/craft.md) — it defines the **Output contract** (the 11-field JSON schema every prompt must follow).
3. Skim a couple of existing prompts to internalize the structure.

## How to add a new prompt

Every prompt is a **structured JSON object** with these 11 fields (empty values stay as `""` / `[]`):

| Field | Requirement |
|---|---|
| `subject` | **Required, non-empty.** Species + breed main subject. |
| `markers` | **Required, array of 2–6 items.** Signature breed features (core 2–4; accessories allowed). |
| `pose` | Composition / pose. |
| `anatomy_guard` | **Required non-empty for realistic styles** (style contains `realistic` / `photograph` / `pet photography` etc.). Guards against extra limbs, deformed faces. |
| `action` | Action / expression. `""` if none. |
| `scene` | Setting / season / time of day. |
| `lens` | Lens / depth-of-field. `""` for non-photographic styles. |
| `lighting` | Light source / quality. |
| `style` | Render / illustration style. |
| `mood` | `""` if none. |
| `palette` | `""` if none. |

### Steps

1. Pick the right species directory: `references/{cats,dogs,rabbits,birds,exotic}/`.
2. Create a new template file `no<NN>-<slug>.md` in the species directory, following the existing entries' format. Include `Metadata` / `Tags` / the ```` ```json ```` block / `Variants`.
3. Update the count in `references/gallery.md`.
4. **Attach an example image** (optional but encouraged): generate the image with the prompt, save to `references/examples/<species>/no<N>.png` (create the directory if needed), and reference it in the entry.
5. Run the validator locally:
   ```bash
   npm run sync:data:check
   npm run validate
   ```
   It must pass with 0 errors.
6. If you edit `references/emoji-library.md` or `references/emoji-templates.md`, refresh and check the packaged data mirror:
   ```bash
   npm run sync:data
   npm run sync:data:check
   ```
7. If you attach or update example images, sync and validate example metadata:
   ```bash
   npm run sync:examples
   npm run validate:examples
   ```
   `validate:examples` is strict: every prompt must point to a real bundled image under `references/examples/<species>/noNN.png` and no entry may still say `preview pending`.
8. Open a PR using the template below.

## Example image guidelines

Example images are what make a pet prompt library trustworthy — they show users exactly what a prompt produces. When contributing one:

- Generate it **with the exact prompt** you're contributing (don't use a different image).
- Resolution: square (1024×1024) or as the entry's `Metadata` size suggests.
- Filename: `no<N>.png` matching the entry number.
- Keep it SFW and pet-appropriate.

## PR template

```
## What this PR adds/changes
- [ ] New prompt (species/breed/style)
- [ ] Marker accuracy fix
- [ ] Example image attached
- [ ] Doc / tooling improvement

## Checklist
- [ ] `npm run validate` passes
- [ ] `npm run sync:data:check` passes if emoji library/templates changed
- [ ] `npm run sync:examples` and `npm run validate:examples` pass if example images changed
- [ ] Entry number and gallery.md count updated
- [ ] breed markers verified against references/pet-breeds.md or a reliable source
```

## Style & tone

- Prompts are in **English** (best for GPT Image 2); metadata/tags may be bilingual.
- Be **breed-accurate** — don't write generic "a cat". Name the breed and 2–4 of its signature features.
- Keep prompts **pet-safe**: no violence, no distress, no anthropomorphism into horror-uncanny territory.

## Reporting issues

Open an issue with: the entry number (or prompt), what's wrong, and a suggested fix. Screenshots of the bad output help a lot.

## License

By contributing, you agree your contributions are licensed under the project's [Apache License 2.0](LICENSE).

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.
