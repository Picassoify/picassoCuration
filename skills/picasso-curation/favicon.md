---
name: favicon-creation
description: Create a centered mark for browser tabs or home screens and export a multi-size favicon.ico, transparent PNGs, an Apple touch icon and HTML head links.
---

# Favicon creation

Choose one recognizable feature of the product that survives at 16 x 16 and 32 x 32.

## Workflow

1. Read the brand name, product copy and design tokens. Reuse a supplied mark when available. Otherwise choose a simple face, silhouette, monogram or emblem and explain its connection to the product.
2. For a selected [IP character](ip.md), keep the defining feature and colors. Use a complete, upright silhouette. Centering a cropped image cannot restore missing details.
3. Start with a transparent source or generate a square mark with the session image tool on a uniform background color absent from the subject. Write the original to `scratch/ip/` or `scratch/favicon/`. Keep the original separate from the export folder.
4. Run [make_favicon.py](../../scripts/make_favicon.py). Check the actual 16 px and 32 px PNGs on light and dark backgrounds for clipping, key color fringes and lost detail.
5. Return the preview, short rationale, file paths and matching head links.

## Prompt skeleton

```text
Create a square 1:1 graphic of one <subject> with <defining feature>.
Show the entire mark upright, centered horizontally and vertically. Fill about 82% of the square on its longest axis.
Use bold rounded contours, broad areas of <brand colors> and clear gaps that survive at 16 x 16.
Fill the background edge to edge with uniform <key color>. Keep that color out of the mark.
Omit small lettering, fine texture, thin lines, shadows, scenery, frames and extra subjects.
```

## Production

Follow the [Python setup](SKILL.md#setup). Run from the picassoCuration folder.

```powershell
py -3 src/cli.py favicon source.png --fill 0.82
```

The tool preserves existing alpha. For opaque inputs, it samples the corners and removes matching colors **throughout** the image. Use `--bg 00FF00` to force a specific key. Lower `--tolerance` if the mark loses color or adjust `--feather` for edge softness. Use an already transparent source if the subject shares the key color.

The tool trims empty space, centers the mark and writes the following files. `--fill` controls the longest side as a fraction of the canvas (0.5 to 0.95). `--master-size` sets the square master in pixels (180 to 4096).

| File | Size in pixels |
| --- | --- |
| `favicon-master.png` | 512 x 512 by default |
| `favicon.ico` | 16, 32 and 48 square |
| `favicon-16x16.png` | 16 x 16 |
| `favicon-32x32.png` | 32 x 32 |
| `apple-touch-icon.png` | 180 x 180 |

## HTML and delivery

Use these paths when the files are served from the site root. Adapt them to the project's public asset directory and replace duplicate links.

```html
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48" />
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png" />
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
```

- [ ] `py -3 src/cli.py verify scratch/favicon --kind favicon` passes.
- [ ] Mark is complete, centered and legible at both small sizes.
- [ ] All five exports open and the ICO contains all three sizes.
- [ ] Head links match the actual public paths.
