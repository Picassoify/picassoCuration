<img width="1200" height="630" alt="share" src="https://github.com/user-attachments/assets/6e5a5582-ab86-49e7-9776-9272bf911662" />

# picassoCuration

Curation makes store and brand media: favicons, Open Graph cards, IP marks, transparent cutouts and promo sizes.

```bash
git clone https://github.com/Picassoify/projectPicasso.git
node projectPicasso setup
git clone https://github.com/Picassoify/picassoCuration.git
```

Start at [projectPicasso](https://github.com/Picassoify/projectPicasso). Read [skills/picasso-curation/SKILL.md](skills/picasso-curation/SKILL.md), then run the commands below from this folder.

Design holds fonts and textures. Taste supplies platform sizes and visual guidance. Use `node projectPicasso setup curation` or set `PICASSO_TASTE` to a Taste checkout. For a favicon, `py -3 src/cli.py doctor favicon` checks just Pillow and the size data. Curation writes files to `scratch/`. Local Design files stay the source of truth. Public CDN: https://picasso-design.nic-58f.workers.dev. Users do not deploy.

## Setup

```powershell
py -3 -m pip install -r scripts/requirements.txt
py -3 -m playwright install chromium
py -3 src/cli.py doctor
```

## Commands

```powershell
py -3 src/cli.py og --brand Fieldnotes --title "Plan a hike with friends"
py -3 src/cli.py favicon source.png
py -3 src/cli.py transparent source.png
py -3 src/cli.py promo --preset thumb-16-9 --brand Fieldnotes --title "Night routes"
py -3 src/cli.py spec og
py -3 src/cli.py verify scratch/og/og-image.png --kind og
```

Read [skills/picasso-curation/SKILL.md](skills/picasso-curation/SKILL.md) before generating.

## Layout

| Path | Role |
|---|---|
| `src/cli.py` | Production CLI, including `verify` |
| `scripts/` | Image tools |
| `skills/picasso-curation/` | Favicon, OG and IP workflows |
| `examples/og/` | Sample cards and static UI captures |
| `scratch/` | Generated output |

Do not copy Design fonts or textures into this folder. Resolve them from picassoDesign.

<p align="right">
  <img src="https://github.com/Picassoify/.github/blob/main/ip.png?raw=true" alt="Picassoify Mark" width="36" />
</p>
