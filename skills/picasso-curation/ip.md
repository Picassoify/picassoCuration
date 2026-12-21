---
name: ip-as-logo
description: Design a simple, personified square IP character or mascot for a product. Propose three product-relevant directions and six independent candidates with a lower-left composition and two character colors.
---

# IP as logo

Create a compact, lovable character with one recognizable silhouette. Design for recognition at 32 x 32. Keep the original square artwork intact.

## Workflow

1. Use the requested subject when given. Otherwise infer the product's purpose, audience and personality from the README, product copy, metadata, manifests and design tokens. If essential context is missing, ask about it in one round, then use the best supported interpretation.
2. Propose three directions. For a named subject, vary its silhouette, secondary color region, defining feature or expression. Otherwise choose three distinct subjects tied to different product attributes. Give each one line in the form `subject / product connection / defining silhouette`.
3. Propose six independent images in one batch. Wait for agreement unless the request already authorizes six outputs or asks to proceed without another confirmation. Follow explicit changes to quantity, distribution or design.
4. For all three directions, label two variants each `A1`, `A2`, `B1`, `B2`, `C1` and `C2`. For one selected direction with six variants, use `A1` through `A6`. Vary expression, silhouette, crop and color strategy. Keep the same lower-left emergence in every candidate unless the user specifies otherwise.
5. Generate a separate full-resolution square for each label. Use parallel jobs when available and authorized, with one shared brief and an individual direction per job. Do not generate a grid or feed previous candidates back as references when comparing independent prompts.
6. Deliver every returned original together, labeled and unchanged. Generate each requested candidate once. Do not rank, reject, repair or automatically retry a result for stylistic variation. Report any missing outputs honestly. Refine or redraw only on request.

## Shape and color

- Build a single readable silhouette from 4 to 7 large shapes. Keep one defining feature such as a broad visor, curled horns or a pouch beak. Show both members of paired features.
- Use a large head, compact body, soft cheeks, heavy rounded contours and blunt tips. Keep two simple eyes and an optional tiny mouth. Omit fine anatomy, thin gaps, repeated texture, outlines, glossy highlights and decorative marks.
- Keep the subject upright, filling about 85 to 95% of the square and emerging from the lower left. A bottom or left crop is welcome when it strengthens that pose. Avoid centered, bottom-center and right-side alternatives by default.
- Use two purposeful character colors in broad regions, reusing them for the face. Choose one solid background color independently. Treat a supplied palette as background options unless the user assigns it differently. Honor explicit color counts and assignments. No color-mode questionnaire is needed.
- Favor a gently muted, clearly chromatic background unless vivid color is requested. Adjust the character colors first to preserve separation against a specified background. Vary color pairings across candidates. Incidental shading within a color family is fine.
- Request a native square around 1536 x 1536 when supported. Preserve the provider's native result, including a 1254 x 1254 square. Keep square corners and avoid resampling just to reach a target number.

## Generation

You generate the image. Use the image tool in this session. Write each original to `scratch/ip/`. Do not wait for a separate image model, and do not substitute an SVG or invent a result.

Describe only the picture in the generation prompt. Omit intended uses such as logo, brand mark, app icon or icon asset, and avoid image-mode terms such as alpha or transparency. Replace the bracketed choices below per candidate. Use only the supplied sentence about depth.

```text
Create one complete full-bleed 1:1 square image with square corners.
Fill every open area and unoccupied corner with uniform solid [background color].
Show one extremely simple, cute [subject] emerging upright from the lower-left corner, filling about 85 to 95% of the square. Keep [defining feature] visible, including both parts of a paired feature.
Build one continuous silhouette from 4 to 7 large, thick, softly rounded shapes with blunt ends. Give it a baby-like expression, two simple eyes and [mouth choice]. Keep it recognizable at 32 x 32.
Use exactly two character colors, [primary] and [secondary], in broad regions. Reuse them for the face. Keep both distinct from the background.
Add an extremely, extremely subtle, almost imperceptible sense of depth through a barely-there neo-skeuomorphic treatment.
Exclude text, watermarks, borders, frames, cards, presentation masks, extra subjects, scenery, fragile lines, sharp tips, texture, photorealistic materials, strong 3D effects and external cast shadows.
```

Keep the exclusions in the prompt. Record the prompt, colors and file path for each candidate.

## Delivery and optional derivatives

Report each label, rationale, corner, colors, prompt mapping, native dimensions and file path. Preserve the original regardless of crop, background, shading or other variations. Skip background-mode analysis by default.

Only when a transparent derivative is requested, use [make_transparent.py](../../scripts/make_transparent.py) on the selected file after the [Python setup](SKILL.md#setup). This command creates a separate PNG with the original canvas and placement.

```powershell
py -3 src/cli.py transparent A1.png
```

For opaque artwork, the tool samples corner colors. If the subject covers several corners, specify the known background with `--bg RRGGBB`. Keying affects matching colors everywhere. Check the copy for missing features or fringes and adjust `--tolerance` or `--feather` as needed. Existing alpha is preserved unless a key is forced.

For other requested outputs, use the [favicon guide](favicon.md) for a complete centered mark or the [Open Graph guide](og.md) for a wide social card.
