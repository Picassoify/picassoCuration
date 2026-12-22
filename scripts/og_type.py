"""Open Graph font selection, balanced wrapping and headline treatments."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from paths import fonts_dir

FONTS = fonts_dir()
# Preset names map to a face and an optional variable weight.
FACES = {
    "manrope": ("manrope/Manrope[wght].ttf", 780),
    "space-grotesk": ("spacegrotesk/SpaceGrotesk[wght].ttf", 700),
    "libre-franklin": ("librefranklin/LibreFranklin[wght].ttf", 830),
    "newsreader": ("newsreader/Newsreader[opsz,wght].ttf", 580),
    "newsreader-italic": ("newsreader/Newsreader-Italic[opsz,wght].ttf", 540),
    "dm-serif": ("dmserifdisplay/DMSerifDisplay-Regular.ttf", None),
    "dm-serif-italic": ("dmserifdisplay/DMSerifDisplay-Italic.ttf", None),
    "barlow-condensed": ("barlowcondensed/BarlowCondensed-Bold.ttf", None),
    "plex-mono": ("ibmplexmono/IBMPlexMono-SemiBold.ttf", None),
}
FAMILIES = ("system", *FACES)
EFFECTS = ("plain", "underline", "highlight", "shadow", "outline", "offset")


def font_face(path: Path | None, bold: bool):
    if path:
        if not path.is_file():
            raise ValueError(f"Font file not found: {path}")
        return ImageFont.truetype(str(path), 24)
    family = "manrope"  # --family system uses the pinned Design face, never Arial.
    filename, weight = FACES[family]
    if not bold:
        filename = filename.replace("-SemiBold.", "-Regular.").replace("-Bold.", "-Regular.")
    font_path = FONTS / filename
    if not font_path.is_file():
        raise ValueError(f"Pinned font missing: {font_path}. Set PICASSO_DESIGN. Do not fall back to Arial.")
    font = ImageFont.truetype(str(font_path), 24)
    if weight:
        axes = font.get_variation_axes()
        values = {b"Weight": weight if bold else 400, b"Optical Size": 24}
        font.set_variation_by_axes([values.get(a["name"], a["default"]) for a in axes])
    return font


def wrap(text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    """Keep whole words intact and measure the ink, including overhangs."""
    lines = []
    line = ""
    for word in text.split():
        trial = f"{line} {word}" if line else word
        left, _, right, _ = font.getbbox(trial)
        if line and right - left > width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def balance(text: str, font: ImageFont.FreeTypeFont, width: int, lines: list[str]) -> list[str]:
    """Find the narrowest measure that keeps the same line count."""
    minimum = 1
    while minimum < width:
        trial_width = (minimum + width) // 2
        trial = wrap(text, font, trial_width)
        if len(trial) > len(lines):
            minimum = trial_width + 1
        else:
            width = trial_width
            lines = trial
    return lines


def get_font(family, path, size, bold=True):
    if path or family == "system":
        # system is an alias for Manrope. OS UI fonts are not loaded.
        return font_face(path, bold).font_variant(size=size)
    filename, weight = FACES[family]
    if not bold:
        filename = filename.replace("-SemiBold.", "-Regular.").replace("-Bold.", "-Regular.")
    font_path = FONTS / filename
    if not font_path.is_file():
        raise ValueError(f"Pinned font missing: {font_path}. Set PICASSO_DESIGN. Do not fall back to Arial.")
    font = ImageFont.truetype(str(font_path), size)
    if weight:
        axes = font.get_variation_axes()
        values = {b"Weight": weight if bold else 400, b"Optical Size": min(size, 72)}
        font.set_variation_by_axes([values.get(a["name"], a["default"]) for a in axes])
    return font


def text_block(label, text, family, path, width, max_lines, sizes, color, *,
               centered=False, effect="plain", accent=None, emphasis=None):
    """Fit a block with space for the effect, without truncation."""
    pad = {"shadow": 10, "outline": 2, "offset": 4, "highlight": 4, "underline": 4}.get(effect, 0)
    limit = width - 2 * pad
    text = " ".join(text.split())
    selected = text.find(emphasis) if emphasis else -1
    if emphasis and selected < 0:
        raise ValueError("--emphasis must occur in the title, including its capitalization")
    for size in sizes:
        font = get_font(family, path, size, bold=label != "subtitle")
        lines = wrap(text, font, limit)
        if len(lines) > max_lines:
            continue
        if len(lines) > 1:
            lines = balance(text, font, limit, lines)
        boxes = [font.getbbox(line) for line in lines]
        if any(r - l > limit for l, _, r, _ in boxes):
            continue
        top = min(t for _, t, _, _ in boxes)
        bottom = max(b for _, _, _, b in boxes)
        step = max(round(size * 1.09), bottom - top + 10)
        height = bottom - top + step * (len(lines) - 1) + 2 * pad
        block = Image.new("RGBA", (width, height))
        draw = ImageDraw.Draw(block)
        offset = 0
        for index, (line, box) in enumerate(zip(lines, boxes)):
            ink_width = box[2] - box[0]
            x = ((width - ink_width) // 2 if centered else pad) - box[0]
            y = pad + index * step - top
            # Draw the entire line once to preserve kerning across the accent span.
            first, last = 0, len(line)
            if emphasis:
                first = max(0, selected - offset)
                last = min(len(line), selected + len(emphasis) - offset)
            offset += len(line) + 1
            if last > first and (effect in ("highlight", "underline") or emphasis):
                left = x + (round(font.getlength(line[:first])) if first else box[0])
                right = x + (round(font.getlength(line[:last])) if last < len(line) else box[2])
                baseline = y + box[3]
                if effect == "underline":
                    draw.rectangle((left, baseline + 1, right - 1, baseline + 4), fill=accent)
                elif effect == "highlight":
                    draw.rectangle((left - 3, baseline - size // 4, right + 2, baseline + 2),
                                   fill=(*accent, 95))
            if effect == "offset":
                draw.text((x + 3, y + 4), line, font=font, fill=accent)
            stroke = 2 if effect == "outline" else 0
            draw.text((x, y), line, font=font, fill=color, stroke_width=stroke, stroke_fill=accent)
            if emphasis and effect == "plain" and last > first:
                rect = (max(0, left), y + box[1], min(width, right), y + box[3])
                span = block.crop(rect)
                tinted = Image.new("RGBA", span.size, accent)
                tinted.putalpha(span.getchannel("A"))
                block.paste(tinted, rect)
        if effect == "shadow":
            shadow = Image.new("RGBA", block.size)
            mask = block.getchannel("A").filter(ImageFilter.GaussianBlur(3))
            shadow.paste((0, 0, 0, 125), (0, 2, width, height + 2), mask)
            shadow.alpha_composite(block)
            return shadow
        return block
    raise ValueError(f"Shorten --{label} to fit {max_lines} line(s) or use a narrower font")


def draw_copy(base, args, width, margin):
    accent = args.accent or args.fg
    centered = args.align == "center"
    body = args.body_family or ("system" if args.family == "system" else "manrope")
    blocks = []

    def add(label, text, lines, sizes, gap, color):
        if not text:
            return
        options = {}
        face = body
        path = args.font if label == "subtitle" else args.bold_font
        if label == "title":
            face = args.family
            options = dict(effect=args.text_effect, accent=accent, emphasis=args.emphasis)
        block = text_block(label, text, face, path, width, lines, sizes, color,
                           centered=centered, **options)
        blocks.append((block, gap if blocks else 0))

    add("badge", args.badge, 1, [22, 20, 18], 0, accent)
    add("title", args.title, 3, range(args.title_size, 47, -2), 28, args.fg)
    add("subtitle", args.subtitle, 2, range(32, 23, -2), 24, args.fg)
    add("brand", args.brand, 1, [26, 24, 22, 20], 44, accent)
    height = sum(block.height + gap for block, gap in blocks)
    if height > base.height - 2 * margin:
        raise ValueError("Copy exceeds the 60px margin. Shorten the title or reduce --title-size.")
    y = (base.height - height) // 2
    for block, gap in blocks:
        y += gap
        base.alpha_composite(block, (margin, y))
        y += block.height
