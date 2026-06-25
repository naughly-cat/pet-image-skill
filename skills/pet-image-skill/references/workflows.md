# Pet Image Workflows

Load this for reference-image edits, pet-photo transformations, inpainting, and high-polish deliverables.

## Reference Photo Rules

- Treat uploaded pet photos as identity sources, not loose inspiration.
- Preserve markings, face shape, coat colors, ear shape, eye color, body proportions, and recognizable expression.
- Change only requested style, scene, background, format, lighting, or composition.
- If breed is unknown, infer cautiously from visible markers and say "mixed breed" rather than inventing certainty.
- Keep collars, tags, or accessories only when the user asks or they are identity-critical.

## Avatar

Use when the user wants a profile image, icon, social avatar, or close-up portrait.

Prompt additions:
- Close-up or half-body composition, clear face silhouette, catchlights in eyes.
- Clean background with low clutter.
- Flattering soft studio light or natural window light.
- Preserve pet identity from reference image when `-i` is used.

CLI shape:

```bash
pet-image -p "soft studio avatar" -i pet.png --preset avatar --breed "Shiba Inu" -f avatar.png
```

## Sticker

Use when the user wants sticker packs, emoji, merch, or cute cutouts.

Prompt additions:
- Readable silhouette, simple pose, crisp outline, minimal props.
- Add "die-cut sticker design" and "clean edge" if the output should be cuttable.
- Avoid overly tiny details that vanish at small sizes.

CLI shape:

```bash
pet-image -p "turn this pet into a cheerful die-cut sticker" -i pet.png --preset sticker -f sticker.png
```

## Wallpaper

Use when the user wants phone wallpapers, desktop wallpapers, lock screens, or cinematic pet scenes.

Prompt additions:
- Leave negative space for icons and clock areas.
- Prefer `tall` for phone wallpapers and `landscape` for desktop.
- Keep the pet large enough to be recognizable after cropping.

CLI shape:

```bash
pet-image -p "cinematic autumn park wallpaper" -i pet.png --preset wallpaper --size tall -f wallpaper.png
```

## Memorial Art

Use when the user wants remembrance, tribute, framed art, or gentle keepsake imagery.

Prompt additions:
- Peaceful, respectful, comforting mood.
- Soft light, dignified expression, warm but restrained color.
- Avoid halos, sadness, medical imagery, or dramatic grief unless explicitly requested.
- Ask one concise question only if the user has not specified tone or text.

CLI shape:

```bash
pet-image -p "warm peaceful memorial portrait with soft golden light" -i pet.png --preset memorial -f memorial.png
```

## Inpainting

Use when the user provides a mask or asks to replace only part of the image.

Rules:
- Require `-i` with `-m`.
- Describe exactly what should change inside the mask.
- Repeat what must stay unchanged outside the mask: pet identity, body, markings, lighting direction, and camera perspective.

CLI shape:

```bash
pet-image -p "replace the background with a quiet flower garden; keep the pet unchanged" -i pet.png -m mask.png --preset portrait
```

## Portrait

Use when the user wants a refined, editorial-style pet portrait (framed art, a premium headshot, or a full-body study) — broader and more composed than a tight avatar.

Prompt additions:
- Natural anatomy with detailed fur or feather texture and catchlights in the eyes.
- A considered pose and a clean or softly graded background that flatters the subject.
- Editorial or fine-art finish; preserve breed markers and pet identity from the reference image when `-i` is used.

CLI shape:

```bash
pet-image -p "refined editorial portrait on a soft gradient backdrop" -i pet.png --preset portrait --breed "Ragdoll" -f portrait.png
```

## Greeting card

Use when the user wants a seasonal card, holiday greeting, birthday/celebration image, or a framed gift print.

Prompt additions:
- A clear focal pet with a warm, seasonal mood and balanced layout.
- Space for an optional short line of text (only add text when the user asks for it).
- Season-appropriate palette and props without crowding the subject.

CLI shape:

```bash
pet-image -p "warm spring holiday card with soft blossoms" -i pet.png --preset card -f card.png
```

## Social post

Use when the user wants a square social-media image, post, or thumbnail that reads instantly.

Prompt additions:
- Strong square composition with the subject large and centered.
- Engaging expression and a clean, punchy color palette.
- Minimal background clutter so the pet stays readable at small sizes.

CLI shape:

```bash
pet-image -p "eye-catching square social post, playful expression" -i pet.png --preset social -f social.png
```

## Multi-reference

Use when the user provides two or more reference pets and wants them together (e.g. "put both my pets in one scene", a duo portrait). This is a known-hard case — image models tend to fuse the two animals, so be deliberate.

Rules:
- Pass each reference with its own `-i`: `-i pet-a.png -i pet-b.png`.
- Describe each subject distinctly: name subject A and its markers, then subject B and its markers, and give each a clear position ("the orange tabby on the left", "the corgi on the right").
- Preserve each pet's identity separately — coat, markings, face shape, eye color — and keep their relative sizes believable.
- State explicitly that the two animals are distinct individuals and must not be blended.
- If the first render merges them, refine by separating the subjects more and simplifying the scene.

CLI shape:

```bash
pet-image -p "two pets side by side in a sunny garden: the orange tabby on the left and the corgi on the right; keep each pet's markings and identity distinct, do not blend them" -i tabby.png -i corgi.png --preset social
```
