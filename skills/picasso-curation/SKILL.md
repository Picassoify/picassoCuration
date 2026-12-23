---
name: picasso-curation
description: Create production favicons, Open Graph cards, IP marks, transparent cutouts and promo sizes with picassoCuration tools. Use when a project needs store media, brand marks, or social images.
---

# picassoCuration

First install is [projectPicasso](https://github.com/Picassoify/projectPicasso): `npx picassoify setup`. This file is the layer guide once `picassoCuration` is on disk.

You are the worker. Curation makes the asset. You generate source art with the session image tool. Design supplies fonts, textures and specs. Taste decides the look. The CLI composites and exports. It does not invent the brand or write the brief. Write outputs to `scratch/`. Do not write into picassoDesign.

## Setup

```powershell
py -3 -m pip install -r scripts/requirements.txt
py -3 -m playwright install chromium
py -3 src/cli.py doctor
```

Doctor checks that HTML capture can launch Chromium.

## Commands

```powershell
py -3 src/cli.py og --brand Fieldnotes --title "Plan a hike with friends" --texture gplay
py -3 src/cli.py favicon source.png
py -3 src/cli.py transparent source.png --bg 00FF00
py -3 src/cli.py promo --preset thumb-16-9 --brand Fieldnotes --title "Night routes"
py -3 src/cli.py spec og
py -3 src/cli.py verify scratch/og/og-image.png --kind og
```

Default outputs land in `scratch/og`, `scratch/favicon`, `scratch/transparent` and `scratch/promo`. After export, run `verify` on the file or favicon folder, then open the PNG.

## Workflows

- Favicon: [favicon.md](favicon.md)
- Open Graph: [og.md](og.md)
- IP mark: [ip.md](ip.md)

## Rules

- Load Design fonts. Do not fall back to Arial.
- Use real page copy. Do not invent claims, reviews or stats.
- Keep the mark readable at 16 px and 32 px, and at the size the page actually displays.
- OG cards are 1200 x 630. Keep essential content 60 px from the edges.
- Inspect the actual PNG before handing it off. Run `verify` on the export.
- Taste hard rules still apply: no glows, no em dashes, no fake proof.
- Write card and promo copy with Taste `unslop.md`. Say what the product does. Do not invent claims.
- When a mark sits in a nav or footer, keep the square, the wordmark, and neighboring icon squares on one size system.
- If the page palette cycles, leftover brand greens in placed art follow that cycle.
