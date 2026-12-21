#!/usr/bin/env python3
"""Export thumbnails, promotional graphics, social posts and store screenshots."""

from __future__ import annotations

import argparse
import io
from pathlib import Path

from PIL import Image, ImageOps

from create_og_image import apply_texture, texture_path
from image_tools import check_output, load_rgba, parse_rgb, report_output
from og_type import FAMILIES, text_block
from og_ui import capture_html
from paths import scratch_dir

# Adapted from html-marketing's size catalog. See LICENSE.html-marketing.txt.
SIZES = {
    "yt-thumb": (3840, 2160),
    "thumb-16-9": (1280, 720),
    "thumb-blog": (1200, 630),
    "play-feature": (1024, 500),
    "cws-promo-tile": (440, 280),
    "cws-marquee": (1400, 560),
    "cws-screenshot": (1280, 800),
    "play-phone": (1080, 1920),
    "ads-wide": (1200, 628),
    "ads-square": (1200, 1200),
    "ads-vertical": (900, 1600),
    "square-1080": (1080, 1080),
    "portrait": (1080, 1350),
    "story-1080": (1080, 1920),
}
SCREENSHOTS = {"cws-screenshot", "play-phone"}


def compose(args, preset):
    w, h = SIZES[preset]
    if args.source:
        if args.source.suffix.lower() in (".htm", ".html"):
            return capture_html(args.source, (w, h)).convert("RGB")
        image = load_rgba(args.source)
        if image.size != (w, h) or image.getchannel("A").getextrema()[0] != 255:
            raise ValueError(f"{preset} needs an opaque {w}x{h} source. For a crop, use --background.")
        return image.convert("RGB")

    base = Image.new("RGBA", (w, h), args.bg)
    if args.background:
        plate = ImageOps.fit(load_rgba(args.background), base.size, Image.Resampling.LANCZOS)
        base.alpha_composite(plate)
    if args.texture:
        apply_texture(base, args.texture, args.texture_opacity, args.texture_scale)

    margin = round(min(w, h) * 0.1)
    stacked = w / h < 1.3
    has_copy = bool(args.title or args.brand)
    copy_width = w - 2 * margin
    region = h
    if args.art:
        art = load_rgba(args.art)
        if not art.getbbox():
            raise ValueError("Artwork is empty")
        if not has_copy:
            rect = (margin, margin, w - margin, h - margin)
        elif stacked:
            region = round(h * 0.43)
            rect = (margin, region, w - margin, h - margin)
        else:
            copy_width = round(w * 0.50)
            rect = (copy_width + 2 * margin, margin, w - margin, h - margin)
        x, y, right, bottom = rect
        art.thumbnail((right - x, bottom - y), Image.Resampling.LANCZOS)
        base.alpha_composite(art, ((x + right - art.width) // 2, (y + bottom - art.height) // 2))

    if has_copy:
        centered = stacked or not args.art
        scale = min(w / 1200, h / 600)
        gap = round(32 * scale) if args.brand and args.title else 0
        blocks = []
        if args.title:
            peak = round((136 if "thumb" in preset else 110) * scale)
            sizes = range(peak, round(48 * scale) - 1, -max(1, round(3 * scale)))
            blocks.append(text_block("title", args.title, args.family, None, copy_width,
                                     3, sizes, args.fg, centered=centered))
        if args.brand:
            sizes = [round(n * scale) for n in (40, 32, 26)]
            blocks.append(text_block("brand", args.brand, "manrope", None, copy_width,
                                     1, sizes, args.accent or args.fg, centered=centered))
        height = sum(b.height for b in blocks) + gap
        if height > region - 2 * margin:
            raise ValueError(f"Shorten the headline or remove the brand for {preset}")
        y = (region - height) // 2
        for block in blocks:
            base.alpha_composite(block, (margin, y))
            y += block.height + gap
    return base.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list-presets", action="version", help="Print export sizes",
                        version="\n".join(f"{key:18} {w}x{h}" for key, (w, h) in SIZES.items()))
    parser.add_argument("--preset", choices=SIZES, nargs="+", required=True)
    parser.add_argument("--source", type=Path, help="Exact screenshot or static HTML at each target size")
    parser.add_argument("--background", type=Path, help="Fill canvas with a center crop")
    parser.add_argument("--art", type=Path, help="Fit a separate subject without cropping")
    parser.add_argument("--title", type=str.strip)
    parser.add_argument("--brand", type=str.strip)
    parser.add_argument("--family", choices=FAMILIES, default="manrope")
    parser.add_argument("--bg", type=parse_rgb, default="102C36")
    parser.add_argument("--fg", type=parse_rgb, default="FFFFFF")
    parser.add_argument("--accent", type=parse_rgb)
    parser.add_argument("--texture", type=texture_path)
    parser.add_argument("--texture-opacity", type=float, default=0.5)
    parser.add_argument("--texture-scale", type=float, default=1)
    parser.add_argument("-d", "--out-dir", type=Path, default=None, help="Default: scratch/promo")
    parser.add_argument("--format", choices=("png", "jpg"), default="png")
    args = parser.parse_args()
    layers = any((args.background, args.art, args.title, args.brand, args.texture))
    if args.source and layers:
        parser.error("Use --source alone for a finished design or compose with separate layers")
    if not args.source and not (args.background or args.title or args.brand or args.art):
        parser.error("Supply a source, artwork, background or copy")
    if not args.source and SCREENSHOTS.intersection(args.preset):
        parser.error("Listing screenshots require --source")
    if any(p.startswith("ads-") for p in args.preset) and (args.title or args.brand):
        parser.error("Use clean artwork for responsive ads. Supply headlines separately in the ad editor.")
    if args.out_dir is None:
        args.out_dir = scratch_dir("promo")
    if not 0 <= args.texture_opacity <= 1 or not 0.1 <= args.texture_scale <= 8:
        parser.error("Texture opacity must be 0 to 1 and scale 0.1 to 8")
    try:
        exports = {}
        for key in dict.fromkeys(args.preset):
            dest = args.out_dir / f"{key}.{args.format}"
            check_output(dest, args.source, args.background, args.art, args.texture)
            image = compose(args, key)
            data = io.BytesIO()
            image.save(data, "JPEG" if args.format == "jpg" else "PNG", quality=93, optimize=True)
            if key.startswith("ads-") and data.tell() > 5120 * 1024:
                parser.error(f"{key} exceeds 5120 KB. Try --format jpg or simplify the artwork.")
            exports[dest] = data.getvalue()
        args.out_dir.mkdir(parents=True, exist_ok=True)
        for dest, data in exports.items():
            dest.write_bytes(data)
            report_output(dest)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
