# picassoCuration

First install is [projectPicasso](https://github.com/Picassoify/projectPicasso): `npx picassoify setup`.

You make the asset. Generate source art with the session image tool. Design is read-only. Taste decides.

1. Run `py -3 src/cli.py doctor`.
2. Read `skills/picasso-curation/SKILL.md`.
3. Check the platform spec with `py -3 src/cli.py spec`.
4. Write outputs to `scratch/`.
5. Run `py -3 src/cli.py verify` on the export, then open the PNG and check size, crop, contrast and small-size legibility.

Use Design fonts and textures. Do not fall back to Arial. Do not invent proof.

When a mark is placed on a page, check it at the displayed size. Footer and nav squares share one size with the other square controls. If the page palette cycles, remap leftover brand greens in the placed art.
