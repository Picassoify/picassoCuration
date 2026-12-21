#!/usr/bin/env python3
"""Compose a 1200x630 Open Graph PNG with optional texture, artwork and HTML metadata."""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageOps

from image_tools import check_output, load_rgba, parse_rgb, report_output
from og_type import EFFECTS, FAMILIES, draw_copy
from og_ui import VIEWPORTS, place_ui
from paths import scratch_dir, textures_dir

WIDTH, HEIGHT = 1200, 630
MARGIN = 60
ART_SIZE = 452
GUTTER = 40
TEXTURES = textures_dir()


def texture_path(value: str) -> Path:
    path = Path(value)
    if path.name == value and not path.suffix:
        path = TEXTURES / f"{value}.png"
    if path.suffix.lower() == ".webp":
        raise argparse.ArgumentTypeError(
            f"Texture {value!r} is WebP. OG textures need a transparent PNG."
        )
    if not path.is_file() or path.suffix.lower() != ".png":
        raise argparse.ArgumentTypeError(
            f"Unknown texture {value!r}. Use --list-textures or supply a local PNG path."
        )
    return path


def apply_texture(base: Image.Image, path: Path, opacity: float, scale: float) -> None:
    tile = load_rgba(path)
    low, high = tile.getchannel("A").getextrema()
    if low == 255 or high == 0:
        raise ValueError("--texture needs a PNG with visible artwork and transparency")
    if opacity == 0:
        return
    if scale != 1:
        w, h = (max(1, round(side * scale)) for side in tile.size)
        # Only resize the visible portion of tiles larger than the card.
        width, height = min(w, base.width), min(h, base.height)
        box = (0, 0, tile.width * width / w, tile.height * height / h)
        tile = tile.resize((width, height), Image.Resampling.LANCZOS, box=box)
    tile.putalpha(tile.getchannel("A").point(lambda a: round(a * opacity)))
    layer = Image.new("RGBA", base.size)
    for y in range(0, base.height, tile.height):
        for x in range(0, base.width, tile.width):
            layer.paste(tile, (x, y))
    base.alpha_composite(layer)


def create_og_image(args) -> Image.Image:
    base = Image.new("RGBA", (WIDTH, HEIGHT), args.bg)
    if args.background:
        plate = ImageOps.fit(load_rgba(args.background), base.size, Image.Resampling.LANCZOS)
        base.alpha_composite(plate)
    if args.texture:
        apply_texture(base, args.texture, args.texture_opacity, args.texture_scale)
    if args.scrim:
        fade = Image.new("L", (WIDTH, 1))
        fade.putdata([round(255 * args.scrim * (1 - x / (WIDTH - 1))) for x in range(WIDTH)])
        base.paste((0, 0, 0, 255), mask=fade.resize(base.size))
    width = WIDTH - 2 * MARGIN
    if args.ui:
        place_ui(base, args.ui, args.ui_mode)
        if args.ui_mode != "split":
            return base.convert("RGB")
        width -= VIEWPORTS["split"][0] + GUTTER
    elif args.mascot or args.split:
        width -= ART_SIZE + GUTTER
    if args.mascot:
        art = load_rgba(args.mascot)
        if not art.getbbox():
            raise ValueError("The --mascot image is fully transparent")
        art.thumbnail((ART_SIZE, ART_SIZE), Image.Resampling.LANCZOS)
        x = WIDTH - MARGIN - (ART_SIZE + art.width) // 2
        base.alpha_composite(art, (x, (HEIGHT - art.height) // 2))

    draw_copy(base, args, width, MARGIN)
    return base.convert("RGB")


def metadata(args) -> str:
    for url in (args.url, args.image_url):
        parts = urlsplit(url)
        if parts.scheme not in ("https", "http") or not parts.hostname or any(c.isspace() for c in url):
            raise ValueError("Use absolute HTTP(S) URLs for --url and --image-url")
    shared = {
        "title": args.title,
        "description": args.subtitle or args.title,
        "image": args.image_url,
        "image:alt": args.alt,
    }
    og = {"type": "website", "url": args.url, "site_name": args.brand, **shared,
          "image:type": "image/png", "image:width": str(WIDTH), "image:height": str(HEIGHT)}
    twitter = {"card": "summary_large_image", **shared}
    return "\n".join(
        f'<meta {attr}="{prefix}:{key}" content="{escape(value)}" />'
        for attr, prefix, tags in (("property", "og", og), ("name", "twitter", twitter))
        for key, value in tags.items()
    ) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--title", type=str.strip)
    parser.add_argument("--brand", type=str.strip)
    parser.add_argument("--subtitle", default="", type=str.strip)
    parser.add_argument("--badge", default="", type=str.strip, help="Short label above the title")
    parser.add_argument("--background", type=Path, help="Full-bleed plate, center-cropped to fit")
    parser.add_argument("--scrim", type=float, default=0, help="Darken the left edge, 0 to 1")
    parser.add_argument("--ui", type=Path, help="Local screenshot or static HTML recreation")
    parser.add_argument("--ui-mode", choices=VIEWPORTS, help="Exact 1:1 (default), inset or split with text")
    textures = parser.add_argument_group("transparent background textures")
    textures.add_argument("--list-textures", action="version", help="List bundled texture names and exit",
                          version="\n".join(sorted(p.stem for p in TEXTURES.glob("*.png") if p.is_file()))
                          or "No bundled textures found. Supply a PNG path.")
    textures.add_argument("--texture", type=texture_path, help="Bundled name or transparent PNG path")
    textures.add_argument("--texture-opacity", type=float, help="Alpha multiplier from 0 to 1 (default 0.5)")
    textures.add_argument("--texture-scale", type=float, help="Tile size multiplier from 0.1 to 8 (default 1)")
    parser.add_argument("--mascot", type=Path, help="Right-hand illustration or screenshot")
    parser.add_argument("--split", action="store_true", help="Keep right side of background clear of text")
    parser.add_argument("--bg", type=parse_rgb, default="102C36", help="Canvas RGB hex")
    parser.add_argument("--fg", type=parse_rgb, default="FFFFFF", help="Text RGB hex")
    parser.add_argument("--accent", type=parse_rgb, help="Brand, badge and emphasis RGB hex")
    typography = parser.add_argument_group("typography")
    typography.add_argument("--list-fonts", action="version", version="\n".join(FAMILIES),
                            help="List font presets and exit")
    typography.add_argument("--family", choices=FAMILIES, default="manrope", help="Headline preset")
    typography.add_argument("--body-family", choices=FAMILIES, help="Supporting text preset")
    typography.add_argument("--font", type=Path, help="Subtitle font file override")
    typography.add_argument("--bold-font", type=Path, help="Title, brand and badge font file override")
    typography.add_argument("--title-size", type=int, default=76, help="Maximum headline size, 48 to 112 px")
    typography.add_argument("--align", choices=("left", "center"), default="left")
    typography.add_argument("--text-effect", choices=EFFECTS, default="plain")
    typography.add_argument("--emphasis", type=str.strip, help="Exact phrase for color, underline or highlight")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Default: scratch/og/og-image.png")
    group = parser.add_argument_group("supply all three to write a sibling .html snippet")
    group.add_argument("--url", type=str.strip, help="Canonical page URL")
    group.add_argument("--image-url", type=str.strip, help="Public URL of the PNG")
    group.add_argument("--alt", type=str.strip, help="Accessible description of the card")
    args = parser.parse_args()
    if not args.texture and (args.texture_opacity is not None or args.texture_scale is not None):
        parser.error("Provide --texture when adjusting texture opacity or scale")
    if args.texture_opacity is None:
        args.texture_opacity = 0.5
    if args.texture_scale is None:
        args.texture_scale = 1.0
    if not 0 <= args.texture_opacity <= 1:
        parser.error("--texture-opacity must be between 0 and 1")
    if not 0.1 <= args.texture_scale <= 8:
        parser.error("--texture-scale must be between 0.1 and 8")
    if args.ui_mode and not args.ui:
        parser.error("--ui-mode requires --ui")
    if args.ui:
        args.ui_mode = args.ui_mode or "exact"
        if args.mascot or args.split:
            parser.error("Use --ui-mode split instead of combining --ui with --mascot or --split")
        if args.ui_mode == "exact" and (args.background or args.texture or args.scrim):
            parser.error("Exact UI mode preserves the source. Use inset or split for a styled background.")
    if (not args.ui or args.ui_mode == "split" or args.url) and (not args.title or not args.brand):
        parser.error("Provide --title and --brand for text layouts and metadata")
    if not 0 <= args.scrim <= 1 or not 48 <= args.title_size <= 112:
        parser.error("--scrim must be 0 to 1 and --title-size must be 48 to 112")
    if args.emphasis and args.text_effect not in ("plain", "underline", "highlight"):
        parser.error("Use --emphasis with plain, underline or highlight")
    if args.accent is None and (args.emphasis or args.text_effect in ("offset", "outline")):
        parser.error("Choose an --accent color for this effect")
    if args.output is None:
        args.output = scratch_dir("og") / "og-image.png"
    if args.output.suffix.lower() != ".png":
        parser.error("Use a .png output path")
    fields = (args.url, args.image_url, args.alt)
    if any(field is not None for field in fields) and not all(fields):
        parser.error("Provide --url, --image-url and --alt together")
    try:
        sources = (args.background, args.texture, args.mascot, args.font, args.bold_font, args.ui)
        check_output(args.output, *sources)
        if args.url:
            snippet = args.output.with_suffix(".html")
            check_output(snippet, *sources)
            html = metadata(args)
        image = create_og_image(args)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        image.save(args.output, "PNG", optimize=True)
        report_output(args.output)
        if args.url:
            snippet.write_text(html, encoding="utf-8")
            report_output(snippet)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
