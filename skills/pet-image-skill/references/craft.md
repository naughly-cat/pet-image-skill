# Pet Prompt Craft Checklist

Load this whenever you draft or repair a pet prompt. Pair it with `gallery.md` and the relevant `references/<species>/no<NN>-<slug>.md` template.

## 1. Breed accuracy (most important)
- Name the **exact breed** (British Shorthair, Ragdoll, Shiba Inu, Holland Lop, blue-and-gold macaw…), not just "a cat/dog".
- Add 2–3 **signature markers**: coat color + pattern, eye color, body shape, ear/carriage, distinctive feature (e.g., British Shorthair = round face, dense blue-grey coat, large copper/gold eyes; Shiba Inu = red sesame coat, white bib, curled tail, upright triangular ears).
- Cross-check markers against `pet-breeds.md`.

## 2. Anatomy correctness
- State pose explicitly ("seated facing camera, all four paws visible", "side profile standing").
- Append a guard clause: **"anatomically correct, correct number of limbs, no extra or fused digits, no warped facial features, no mutants."**
- For birds: correct beak shape, full plumage, two legs; for fish: correct fin count.

## 3. Action & expression
- One clear action/expression ("tilting head curiously", "tongue out mid-run", "half-asleep, content").

## 4. Scene & environment
- Concrete setting + season/time ("sunlit autumn park, maple leaves falling", "rain-soaked neon Tokyo alley at night").

## 5. Lens & lighting (quality lever)
- Lens: 85mm f/1.4 shallow depth-of-field portrait, 50mm f/1.8, 105mm macro, wide-angle.
- Light: golden hour, soft studio Rembrandt, overcast diffuse, neon rim-light, backlight silhouette.

## 6. Style
- Realistic photo / watercolor / oil painting / anime chibi / stylized 3D / cyberpunk / holiday / ink — pick one, and describe visual traits rather than relying only on brand or artist names.

## 7. Pet-safe
- No dangerous, violent, or inappropriate content. Memorial subjects use a dignified, gentle, candlelit tone.

## Output contract
The prompt is a **structured JSON object**. Each field maps to one element of the craft checklist above. Keep fields empty (`""` or `[]`) rather than omitting them, so the schema stays uniform.

### Schema
| Field | Craft element | Notes |
|---|---|---|
| `subject` | §1 breed | The species + breed main subject, e.g. `"A British Shorthair cat"`. |
| `markers` | §1 markers | Array of 2–6 signature breed features (core 2–4, may include accessories). |
| `pose` | §2 pose | Explicit pose/composition. |
| `anatomy_guard` | §2 guard | The guard clause; leave `""` for non-realistic styles if not needed. |
| `action` | §3 action | One clear action/expression; `""` if none. |
| `scene` | §4 scene | Concrete setting + season/time. |
| `lens` | §5 lens | Lens/depth-of-field; `""` for non-photographic styles. |
| `lighting` | §5 light | Light source/mood. |
| `style` | §6 style | Render/illustration style. |
| `mood` | mood | `""` if none. |
| `palette` | color | `""` if none. |

### Assembly order (when a host tool needs plain text)
Concatenate the non-empty fields in this order, flowing as one English paragraph:
**subject → markers → pose → anatomy_guard → action → scene → lens → lighting → style → mood → palette**.

English works best for gpt-image-2.

### Example
```json
{
  "subject": "A professional studio portrait of a British Shorthair cat",
  "markers": ["round face", "dense plush blue-grey coat", "large copper-gold eyes", "stocky body"],
  "pose": "seated facing the camera on a teal velvet cushion, all four paws visible",
  "anatomy_guard": "anatomically correct, correct number of limbs, no extra digits, no warped features",
  "action": "",
  "scene": "seamless warm-grey backdrop",
  "lens": "85mm f/1.4, shallow depth of field, tack-sharp eyes",
  "lighting": "soft Rembrandt key light from camera-left, gentle fill",
  "style": "high-end pet photography",
  "mood": "",
  "palette": ""
}
```
Assembled: *A professional studio portrait of a British Shorthair cat, round face, dense plush blue-grey coat, large copper-gold eyes, stocky body, seated facing the camera on a teal velvet cushion, all four paws visible, anatomically correct, correct number of limbs, no extra digits, no warped features, seamless warm-grey backdrop, 85mm f/1.4, shallow depth of field, tack-sharp eyes, soft Rembrandt key light from camera-left, gentle fill, high-end pet photography.*
