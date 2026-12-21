#!/usr/bin/env python3
"""Save a transparent copy of a selected IP image without changing its framing."""

from __future__ import annotations

import argparse
from pathlib import Path

from image_tools import add_key_options, check_output, cutout, report_output
from paths import scratch_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_key_options(parser)
    parser.add_argument("-o", "--output", type=Path, help="Default: scratch/transparent/<stem>-transparent.png")
    args = parser.parse_args()
    output = args.output or (scratch_dir("transparent") / f"{args.input.stem}-transparent.png")
    if output.suffix.lower() != ".png":
        parser.error("Use a .png output path")
    try:
        img = cutout(args.input, args.bg, args.tolerance, args.feather)
        check_output(output, args.input)
        output.parent.mkdir(parents=True, exist_ok=True)
        img.save(output, "PNG", optimize=True)
        report_output(output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
