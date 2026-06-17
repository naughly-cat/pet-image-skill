# Gallery index — pet prompt library

> 30 条精选宠物 prompt，按物种组织。每条 prompt 是 `references/<species>/no<NN>-<slug>.md` 下的一个独立模板文件。

## Species directories

| Species | Directory | Count |
|---|---|---|
| 🐱 Cats | [`cats/`](cats) | 6 |
| 🐶 Dogs | [`dogs/`](dogs) | 6 |
| 🐰 Rabbits | [`rabbits/`](rabbits) | 6 |
| 🐦 Birds | [`birds/`](birds) | 6 |
| 🐹 Exotic | [`exotic/`](exotic) | 6 |

## Template file format

Each template file (`no<NN>-<slug>.md`) follows the standard skeleton:

1. `# No. NN · Title` — entry number + title
2. `> 物种 ｜ 风格 ｜ 用途 ｜ 尺寸` + `> 品种` — metadata blockquote
3. **适用范围** — when to use this template
4. **不要用于** — when to pick a different template (routing)
5. **元数据** — `Image` / `Tags`
6. **主模板（结构化 JSON）** — a ` ```json ` code block with the prompt (schema in `craft.md` § Output contract)
7. **变体建议** — variations built on the main template
8. **避免事项** — pitfalls to avoid

## Counts

- **30** prompts total (6 per species × 5 species)
- **8** current styles: Realistic / Watercolor / Oil / Anime / 3D cartoon / Cyberpunk / Ink / Holiday
- **5** species: cat / dog / rabbit / bird / exotic

## Routing table

| No. | Species | Breed | Style | Use | Template | Example |
|---:|---|---|---|---|---|---|
| 1 | cat | British Shorthair | Realistic | avatar | [no01-british-shorthair-studio-portrait.md](cats/no01-british-shorthair-studio-portrait.md) | yes |
| 2 | cat | Ragdoll | Realistic | social | [no02-ragdoll-in-a-blooming-garden.md](cats/no02-ragdoll-in-a-blooming-garden.md) | pending |
| 3 | cat | Orange tabby | Watercolor | card | [no03-orange-tabby-watercolor-on-a-windowsill.md](cats/no03-orange-tabby-watercolor-on-a-windowsill.md) | yes |
| 4 | cat | Persian | Oil painting | avatar | [no04-persian-cat-renaissance-oil-portrait.md](cats/no04-persian-cat-renaissance-oil-portrait.md) | yes |
| 5 | cat | Scottish Fold | Anime | sticker | [no05-scottish-fold-cherry-blossom-anime-sticker.md](cats/no05-scottish-fold-cherry-blossom-anime-sticker.md) | yes |
| 6 | cat | Tuxedo | Cyberpunk | wallpaper | [no06-tuxedo-cat-in-neon-cyberpunk-alley.md](cats/no06-tuxedo-cat-in-neon-cyberpunk-alley.md) | pending |
| 7 | dog | Golden Retriever | Realistic | wallpaper | [no07-golden-retriever-autumn-park.md](dogs/no07-golden-retriever-autumn-park.md) | yes |
| 8 | dog | Shiba Inu | Realistic | avatar | [no08-shiba-inu-healing-smile-close-up.md](dogs/no08-shiba-inu-healing-smile-close-up.md) | pending |
| 9 | dog | Pembroke Corgi | 3D cartoon | sticker | [no09-corgi-stylized-3d.md](dogs/no09-corgi-stylized-3d.md) | yes |
| 10 | dog | Siberian Husky | Cyberpunk | social | [no10-husky-neon-dj-booth.md](dogs/no10-husky-neon-dj-booth.md) | yes |
| 11 | dog | Samoyed | Realistic | wallpaper | [no11-samoyed-in-pristine-snow.md](dogs/no11-samoyed-in-pristine-snow.md) | pending |
| 12 | dog | Border Collie | Watercolor | card | [no12-border-collie-watercolor-lavender-field.md](dogs/no12-border-collie-watercolor-lavender-field.md) | pending |
| 13 | rabbit | Holland Lop | Watercolor | card | [no13-holland-lop-in-a-wildflower-meadow.md](rabbits/no13-holland-lop-in-a-wildflower-meadow.md) | yes |
| 14 | rabbit | Grey rabbit | Watercolor | wallpaper | [no14-grey-rabbit-under-a-full-moon.md](rabbits/no14-grey-rabbit-under-a-full-moon.md) | pending |
| 15 | rabbit | Holland Lop | Anime | sticker | [no15-brown-lop-anime-strawberry-world.md](rabbits/no15-brown-lop-anime-strawberry-world.md) | yes |
| 16 | rabbit | Netherland Dwarf | Realistic | social | [no16-netherland-dwarf-in-a-teacup.md](rabbits/no16-netherland-dwarf-in-a-teacup.md) | pending |
| 17 | rabbit | Generic white rabbit | 3D cartoon | social | [no17-white-rabbit-3d-explorer.md](rabbits/no17-white-rabbit-3d-explorer.md) | pending |
| 18 | rabbit | Lionhead | Holiday | card | [no18-lionhead-rabbit-spring-holiday-card.md](rabbits/no18-lionhead-rabbit-spring-holiday-card.md) | pending |
| 19 | bird | Blue-and-gold Macaw | Realistic | wallpaper | [no19-blue-and-gold-macaw-on-a-tropical-branch.md](birds/no19-blue-and-gold-macaw-on-a-tropical-branch.md) | yes |
| 20 | bird | Eurasian Eagle Owl | Realistic | avatar | [no20-eagle-owl-in-moonlight.md](birds/no20-eagle-owl-in-moonlight.md) | pending |
| 21 | bird | Peach-faced Lovebird | Watercolor | card | [no21-lovebirds-on-a-cherry-branch-watercolor.md](birds/no21-lovebirds-on-a-cherry-branch-watercolor.md) | yes |
| 22 | bird | Common Kingfisher | Ink/Chinese | wallpaper | [no22-kingfisher-at-a-lotus-pond-ink-watercolor.md](birds/no22-kingfisher-at-a-lotus-pond-ink-watercolor.md) | pending |
| 23 | bird | Generic owl | Anime | sticker | [no23-chibi-baby-owl-anime-wizard.md](birds/no23-chibi-baby-owl-anime-wizard.md) | pending |
| 24 | bird | Emperor penguin chick | 3D cartoon | social | [no24-3d-baby-penguin-on-ice.md](birds/no24-3d-baby-penguin-on-ice.md) | pending |
| 25 | exotic | Syrian (Golden) Hamster | 3D cartoon | social | [no25-syrian-hamster-in-a-cozy-3d-house.md](exotic/no25-syrian-hamster-in-a-cozy-3d-house.md) | yes |
| 26 | exotic | African Pygmy Hedgehog | 3D cartoon | sticker | [no26-hedgehog-3d-baker.md](exotic/no26-hedgehog-3d-baker.md) | pending |
| 27 | exotic | Panther Chameleon | Cyberpunk | wallpaper | [no27-panther-chameleon-bioluminescent-cyberpunk.md](exotic/no27-panther-chameleon-bioluminescent-cyberpunk.md) | yes |
| 28 | exotic | (fantasy) butterfly | Cyberpunk | wallpaper | [no28-mechanical-butterfly-steampunk-cyberpunk.md](exotic/no28-mechanical-butterfly-steampunk-cyberpunk.md) | pending |
| 29 | exotic | Chinchilla | Anime | avatar | [no29-chinchilla-storybook-forest-spirit.md](exotic/no29-chinchilla-storybook-forest-spirit.md) | pending |
| 30 | exotic | Ryukin goldfish | Ink/Chinese | card | [no30-ryukin-goldfish-chinese-ink-watercolor.md](exotic/no30-ryukin-goldfish-chinese-ink-watercolor.md) | pending |

## Adding a new prompt

See [`CONTRIBUTING.md`](../../CONTRIBUTING.md) / [`贡献指南`](../../CONTRIBUTING.zh.md). Run `npm run validate` from the package root after editing.
