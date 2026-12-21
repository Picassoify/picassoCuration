"""Shared image loading, output checks and flat-color background removal."""

from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageOps


def parse_rgb(value: str) -> tuple[int, int, int]:
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", value):
        raise argparse.ArgumentTypeError("Expected RRGGBB or #RRGGBB")
    r, g, b = bytes.fromhex(value.removeprefix("#"))
    return r, g, b


def load_rgba(path: Path) -> Image.Image:
    with Image.open(path) as source:
        return ImageOps.exif_transpose(source).convert("RGBA")


def check_output(output: Path, *sources: Path | None) -> None:
    for source in sources:
        if source is None:
            continue
        if output.resolve() == source.resolve() or (output.exists() and output.samefile(source)):
            raise ValueError(f"Choose a different output to preserve {source}")
    if output.is_dir():
        raise ValueError(f"Expected a file path, got directory {output}")


def report_output(path: Path) -> None:
    # A legacy Windows console may not represent the user's full filename.
    encoding = sys.stdout.encoding or "utf-8"
    print("Wrote", str(path).encode(encoding, "backslashreplace").decode(encoding))


def add_key_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("input", type=Path, help="Solid background or existing transparency")
    parser.add_argument("--bg", type=parse_rgb, help="Force removal of an RRGGBB color")
    parser.add_argument("--tolerance", type=float, default=30, help="RGB key radius (default 30)")
    parser.add_argument("--feather", type=float, default=8, help="Extra radius for soft edges (default 8)")


def nearest_bg_color(img: Image.Image) -> tuple[int, int, int]:
    w, h = img.size
    inset = min(10, min(w, h) // 8)
    samples = [
        img.getpixel((x, y))[:3]
        for pad in (0, inset)
        for x in (pad, w - 1 - pad)
        for y in (pad, h - 1 - pad)
    ]
    return Counter(samples).most_common(1)[0][0]


def cutout(
    path: Path, bg: tuple[int, int, int] | None, tolerance: float, feather: float
) -> Image.Image:
    if not all(math.isfinite(v) and v >= 0 for v in (tolerance, feather)):
        raise ValueError("--tolerance and --feather must be finite and non-negative")
    img = load_rgba(path)
    # RGB under transparent pixels is arbitrary. Sampling it can erase the mark.
    if bg is not None or img.getchannel("A").getextrema()[0] == 255:
        key = bg or nearest_bg_color(img)
        pixels = img.load()
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = pixels[x, y]
                distance = math.dist((r, g, b), key)
                if distance <= tolerance:
                    pixels[x, y] = (r, g, b, 0)
                elif distance < tolerance + feather:
                    pixels[x, y] = (r, g, b, round(a * (distance - tolerance) / feather))
    if not img.getchannel("A").getbbox():
        raise ValueError("No visible subject. Check the input, --bg and --tolerance.")
    return img
