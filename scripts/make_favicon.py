#!/usr/bin/env python3
"""Center a mark and export transparent favicon PNGs and a multi-size ICO."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from image_tools import add_key_options, check_output, cutout, report_output
from paths import scratch_dir

SIZES_ICO = [(16, 16), (32, 32), (48, 48)]
APPLE_TOUCH = 180


def fit_centered(img: Image.Image, size: int, fill_ratio: float) -> Image.Image:
    bbox = img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if not bbox:
        raise ValueError("No visible mark after background removal")
    subject = img.crop(bbox)
    scale = round(size * fill_ratio) / max(subject.size)
    dims = tuple(max(1, round(side * scale)) for side in subject.size)
    subject = subject.resize(dims, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size))
    # The subject already carries its alpha. A second paste mask would square it.
    canvas.paste(subject, ((size - subject.width) // 2, (size - subject.height) // 2))
    return canvas


def process(
    input_path: Path,
    out_dir: Path,
    fill_ratio: float = 0.82,
    tolerance: float = 30,
    feather: float = 8,
    bg: tuple[int, int, int] | None = None,
    master_size: int = 512,
) -> dict[str, Path]:
    if not 0.5 <= fill_ratio <= 0.95:
        raise ValueError("--fill must be between 0.5 and 0.95")
    if not APPLE_TOUCH <= master_size <= 4096:
        raise ValueError("--master-size must be between 180 and 4096")

    source = cutout(input_path, bg, tolerance, feather)
    master = fit_centered(source, master_size, fill_ratio)
    outputs = {
        "master": out_dir / "favicon-master.png",
        "png32": out_dir / "favicon-32x32.png",
        "png16": out_dir / "favicon-16x16.png",
        "apple": out_dir / "apple-touch-icon.png",
        "ico": out_dir / "favicon.ico",
    }
    for path in outputs.values():
        check_output(path, input_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    master.save(outputs["master"], "PNG", optimize=True)
    for key, size in (("png32", 32), ("png16", 16), ("apple", APPLE_TOUCH)):
        png = master.resize((size, size), Image.Resampling.LANCZOS)
        png.save(outputs[key], "PNG", optimize=True)
    master.save(outputs["ico"], "ICO", sizes=SIZES_ICO)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_key_options(parser)
    parser.add_argument("-d", "--out-dir", type=Path, default=None, help="Default: scratch/favicon")
    parser.add_argument("--fill", type=float, default=0.82, help="Fraction of master (default 0.82)")
    parser.add_argument("--master-size", type=int, default=512, help="Square master in pixels")
    args = parser.parse_args()
    if args.out_dir is None:
        args.out_dir = scratch_dir("favicon")
    try:
        outputs = process(
            args.input, args.out_dir, args.fill, args.tolerance,
            args.feather, args.bg, args.master_size,
        )
        for path in outputs.values():
            report_output(path)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
