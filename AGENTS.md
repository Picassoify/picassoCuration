# picassoCuration

From the workspace, clone [projectPicasso](https://github.com/Picassoify/projectPicasso) once with `git clone https://github.com/Picassoify/projectPicasso.git`, then run `node projectPicasso setup`.

You make the asset. Generate source art with the session image tool. Design is read-only. Taste decides.

1. Run `py -3 src/cli.py doctor <job>` with favicon, og, promo, transparent or spec. The full doctor includes HTML capture.
2. Read the installed picasso-curation skill or `../picassoTaste/skills/picasso-curation/SKILL.md`.
3. For platform exports check the relevant Taste spec with `py -3 src/cli.py spec og` or substitute its platform.
4. Write outputs to `scratch/`.
5. Run `py -3 src/cli.py verify` on the export, then open the PNG and check size, crop, contrast and small-size legibility.

Use Design fonts and textures. Do not fall back to Arial. Do not invent proof.

When a mark is placed on a page, check it at the displayed size. Footer and nav squares share one size with the other square controls. If the page palette cycles, remap leftover brand greens in the placed art.
