---
name: opengraph-creation
description: Create a 1200 x 630 Open Graph image and metadata for a link preview or social card. Combine typography, text effects, transparent textures, screenshots or editable HTML interface recreations.
---

# Open Graph creation

Make one card per page. A reader should recognize the product and understand what the link opens at a glance.

Compare the [example cards](../../examples/og/previews/) before composing a new one. Run examples from the picassoCuration folder after the [Python setup](SKILL.md#setup).

## Workflow

1. Read the page heading, description and canonical URL. Check existing head tags, asset paths, type and colors. Use the page's actual promise and avoid invented claims.
2. Write one short headline and the brand name. Add a subtitle only if it contributes new information. Reserve the badge for a meaningful label such as a release or event.
3. Choose the layout below. Reuse a selected [IP character](ip.md), original illustration or real product screenshot where it explains the page. Generate a background only when the layout needs one.
4. Run [create_og_image.py](../../scripts/create_og_image.py). Review the PNG at full size and about 300 px wide. Check spelling, glyphs, contrast, image crop and line breaks.
5. Deliver the image, layout choice, alt text and page-specific metadata. Use the site's existing metadata mechanism when integrating. Replace conflicting tags instead of adding duplicates.

## Layout and type

| Layout | Inputs | Composition |
| --- | --- | --- |
| Type only | `--bg` and `--fg` | Up to 1080 px of text width on a flat brand color |
| Split | `--mascot` | 588 px of copy, a 40 px gap and a visual up to 452 x 452 px |
| Full background | `--background` with `--split` | Text on the left, artwork already in the right half of the plate |

The canvas is **1200 x 630 px**. Keep essential material inside the central **1080 x 510 px** area, 60 px from each edge. Backgrounds fill the canvas with a center crop. A separate mascot retains its proportions and transparency. Omit `--split` on a quiet background to let type use the full width.

Use up to three headline lines, two subtitle lines and one line each for the brand and optional badge. The tool reduces type within a limited range and reports copy that still overflows. Edit the copy or change the layout if this happens. Supply `--bold-font` and `--font` with local font files for brand typography or additional language coverage. Set `--accent` for the badge and brand. Check that all text contrasts with the area behind it.

## Typography and effects

Choose a family that fits the product. Match existing brand type first. For a new treatment, try one of the presets below. `--list-fonts` prints every available preset.

| Headline preset | Typical use |
| --- | --- |
| `manrope`, `space-grotesk`, `libre-franklin` | Product launches and feature pages |
| `newsreader`, `newsreader-italic`, `dm-serif`, `dm-serif-italic` | Publication titles, essays and editorial cards |
| `barlow-condensed` | Short poster headlines |
| `plex-mono` | Code examples and developer tools |

Set `--family` for the headline and `--body-family` for the other text. The default headline and supporting copy use Manrope from picassoDesign. `--family system` is the same Manrope face. File overrides take precedence. Do not fall back to Arial. The seven [Design families](../../../picassoDesign/fonts/) come from [Google Fonts](https://github.com/google/fonts), with an OFL.txt in each family folder.

```powershell
py -3 src/cli.py og --brand Meridian --title "The quiet coast" --family newsreader-italic --align center --title-size 108 --emphasis coast --text-effect underline --accent EDCFA8 -o scratch/og/coast.png
```

- Choose `--align left` or `--align center`. The maximum headline size is configurable from 48 to 112 px with `--title-size`. The default is 76 px.
- With `--text-effect plain`, use `--emphasis "exact words"` and `--accent` to recolor the first matching phrase. With `underline` or `highlight`, the same phrase limits the line or marker to those words. Omit the phrase to treat the entire headline.
- Use `shadow` for a short neutral shadow, `outline` for an accent stroke or `offset` for a small solid print shadow. Supply a distinct `--accent` for an outline or offset. Check thin strokes at thumbnail size.
- If a photo competes with left-aligned text, try `--scrim 0.35`. It adds a black overlay that fades from left to right. Set strength from 0 to 1. Separate artwork and text stay above it.

## Product UI

Use `--ui` with a local screenshot or an editable static HTML file. Use the real screenshot when exact fidelity matters. For a simulation, copy [the sample dashboard](../../examples/og/ui/traffic.html) and rebuild the relevant state from the supplied UI, matching its type, spacing, colors and visible controls. Replace example data, omit private details and identify the recreation in the handoff. Check the resulting PNG against the reference at full size.

| `--ui-mode` | Viewport | Behavior |
| --- | --- | --- |
| `exact` (default) | 1200 x 630 | Preserve every RGB pixel of an opaque screenshot, or render HTML at one device pixel per CSS pixel. No frame or overlay. |
| `inset` | 1080 x 510 | Center the interface on the card with rounded corners and a soft shadow. |
| `split` | 520 x 480 | Put the UI on the right and the title and brand on the left. |

Inset and split fit image files proportionally without enlargement. HTML lays out at the selected viewport. In exact and inset modes the title and brand are used only for optional metadata. Choose split to show copy beside the UI.

Screenshot input needs only Pillow. HTML capture uses Playwright and Chromium from the Curation setup. Doctor fails if Chromium cannot launch.

```powershell
py -3 src/cli.py og --ui examples/og/ui/traffic.html --ui-mode exact -o scratch/og/dashboard.png
py -3 src/cli.py og --ui scratch/og/dashboard.png --ui-mode inset --bg C4D9F3 --texture gplay -o scratch/og/inset.png
py -3 src/cli.py og --ui examples/og/ui/traffic.html --ui-mode split --brand Relay --title "Watch your API traffic" --family manrope --emphasis "API traffic" --accent 8AC4FE --bg 0D203B -o scratch/og/split.png
```

Keep linked CSS, fonts and images in the HTML folder or its subfolders. The renderer disables page scripts and blocks remote files. Supply a screenshot for a running app or a page that depends on JavaScript.

## Transparent textures

Use a [Design texture](../../../picassoDesign/textures/) by name or supply a local transparent PNG. The tool repeats the tile over the brand color or background image, then draws the mascot and type. The final card stays opaque. Omit `--texture` for a plain background.

From picassoCuration, list the presets or try a textured card.

```powershell
py -3 src/cli.py og --list-textures
py -3 src/cli.py og --brand "Fieldnotes" --title "A guide to the night sky" --subtitle "Find the constellations you can see this month." --bg 102C36 --accent B7DFCD --texture inspiration-geometry --texture-opacity 0.45 -o scratch/og/sky.png
```

- Try `zig-zag` for fine detail, `green-fibers` for grain, or `inspiration-geometry` for larger shapes. For a custom tile, use `--texture "art/paper grain.png"`.
- `--texture-opacity` multiplies the tile's original alpha from 0 to 1 (default 0.5). Lower it if the pattern competes with the headline.
- `--texture-scale` changes the repeat size from 0.1 to 8 (default 1). Use 0.5 for twice as many repeats per axis or 2 for larger shapes. Check seams and fine patterns at thumbnail size.

Textures live in picassoDesign. Prefer PNG tiles. WebP textures are for study, not OG tiling.

## Prompt skeleton for an optional background

```text
Compose one full-bleed horizontal background at 1200 x 630, about 1.91:1.
Use a flat <brand color> field. Keep the left 55% quiet and clear for <light or dark> type.
Place one <product-relevant subject> on the right, with its defining feature at least 60 px from the edges.
Match <reference style and palette>. Use a strong silhouette and clean shapes that read at thumbnail size.
Leave out lettering, numbers, watermarks, borders, decorative glows and extra subjects.
```

Set the headline and labels in Python. If supplying separate artwork with `--mascot`, leave the background free of a second focal subject.

## Production

Follow the [Python setup](SKILL.md#setup) and run from the picassoCuration folder. This example needs no artwork.

```powershell
py -3 src/cli.py og --brand "Fieldnotes" --title "Plan a hike with friends" --subtitle "Compare routes and save one map for the group." --accent B7DFCD --url https://example.org/routes --image-url https://example.org/routes.png --alt "Fieldnotes. Plan a hike with friends. Compare routes and save one map for the group." -o scratch/og/routes.png
```

For a split card using a selected transparent character, run the following with your own artwork.

```powershell
py -3 src/cli.py og --brand "Fieldnotes" --title "Plan a hike with friends" --badge "Group routes" --mascot scratch/transparent/fox.png --bg 102C36 --fg FFFFFF --accent B7DFCD -o scratch/og/group-routes.png
```

## Metadata and delivery

Passing `--url`, `--image-url` and `--alt` together writes a sibling HTML fragment, such as `out/routes.html`. It includes Open Graph page, site, image, dimensions and alt tags plus Twitter large image card tags. The subtitle supplies the description, falling back to the title. Edit the fragment for a distinct page description or page type.

Use the canonical page URL and the absolute public PNG URL. For a local draft, omit all three flags and provide the proposed alt text separately. The example domain is illustrative.

- [ ] `py -3 src/cli.py verify scratch/og/card.png --kind og` passes.
- [ ] PNG is opaque, exactly 1200 x 630 and legible at thumbnail size.
- [ ] Title, brand, artwork and any subtitle match the target page.
- [ ] Alt text communicates meaningful copy and visuals.
- [ ] Metadata points to the intended page and image. When deployed, check that both URLs load without sign-in and the rendered head contains one set of tags.
