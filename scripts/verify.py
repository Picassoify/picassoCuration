#!/usr/bin/env python3
"""Check a finished curation export independently of how it was made."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from specs import asset_sizes, favicon_sizes, promo_sizes


def fail(message: str) -> None:
    print(json.dumps({"ok": False, "error": message}, indent=2))
    raise SystemExit(1)


def open_image(path: Path) -> Image.Image:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"missing or empty file: {path}")
    try:
        image = Image.open(path)
        image.load()
        return image
    except OSError as exc:
        raise ValueError(f"unreadable image: {path}") from exc


def opaque(image: Image.Image) -> bool:
    if image.mode == "RGB":
        return True
    if "A" not in image.getbands():
        return image.mode in {"RGB", "L"}
    return image.getchannel("A").getextrema()[0] == 255


def verify_og(path: Path) -> dict:
    image = open_image(path)
    issues = []
    expected = asset_sizes("open-graph", "og:image")[0]
    if image.size != expected:
        issues.append(f"OG card must be {expected[0]}x{expected[1]}, got {image.size[0]}x{image.size[1]}")
    if not opaque(image):
        issues.append("OG card must be opaque")
    if path.suffix.lower() != ".png":
        issues.append("OG card must be a PNG")
    return {
        "kind": "og",
        "path": str(path),
        "size": list(image.size),
        "mode": image.mode,
        "bytes": path.stat().st_size,
        "issues": issues,
    }


def verify_favicon(path: Path) -> dict:
    folder = path if path.is_dir() else path.parent
    issues = []
    files = {}
    sizes, touch, master = favicon_sizes()
    pngs = {f"favicon-{w}x{h}.png": (w, h) for w, h in sizes[:2]}
    pngs["apple-touch-icon.png"] = (touch, touch)
    pngs["favicon-master.png"] = (master, master)
    for name, size in pngs.items():
        file = folder / name
        if not file.is_file():
            issues.append(f"missing {name}")
            continue
        image = open_image(file)
        files[name] = {"size": list(image.size), "mode": image.mode}
        if image.size != size:
            issues.append(f"{name} must be {size[0]}x{size[1]}, got {image.size[0]}x{image.size[1]}")
    ico = folder / "favicon.ico"
    if not ico.is_file() or ico.stat().st_size == 0:
        issues.append("missing favicon.ico")
    else:
        try:
            with Image.open(ico) as image:
                ico_sizes = sorted({tuple(item) for item in image.ico.sizes()}) if hasattr(image, "ico") else []
        except OSError:
            issues.append("favicon.ico is unreadable")
            ico_sizes = []
        files["favicon.ico"] = {"sizes": [list(item) for item in ico_sizes]}
        needed = set(sizes)
        if not needed.issubset(set(ico_sizes)):
            issues.append(f"favicon.ico must contain {sizes}")
    return {"kind": "favicon", "path": str(folder), "files": files, "issues": issues}


def verify_transparent(path: Path) -> dict:
    image = open_image(path)
    issues = []
    if path.suffix.lower() != ".png":
        issues.append("transparent export must be a PNG")
    if image.mode != "RGBA":
        issues.append(f"transparent export must be RGBA, got {image.mode}")
        alpha = None
    else:
        alpha = image.getchannel("A")
        low, high = alpha.getextrema()
        if high == 0:
            issues.append("transparent export has no visible subject")
        if low == 255:
            issues.append("transparent export has no transparent pixels")
    return {
        "kind": "transparent",
        "path": str(path),
        "size": list(image.size),
        "mode": image.mode,
        "issues": issues,
    }


def verify_promo(path: Path, preset: str | None) -> dict:
    image = open_image(path)
    issues = []
    name = preset or path.stem
    sizes = promo_sizes()
    if name not in sizes:
        raise ValueError("promo verify needs --preset or a filename that matches a preset")
    expected = sizes[name]
    if image.size != expected:
        issues.append(f"{name} must be {expected[0]}x{expected[1]}, got {image.size[0]}x{image.size[1]}")
    if not opaque(image):
        issues.append("promo export must be opaque")
    return {
        "kind": "promo",
        "path": str(path),
        "preset": name,
        "size": list(image.size),
        "mode": image.mode,
        "issues": issues,
    }


def infer_kind(path: Path) -> str:
    if path.is_dir() or path.name == "favicon.ico" or path.name.startswith("favicon-"):
        return "favicon"
    if path.suffix.lower() == ".png":
        with open_image(path) as image:
            if image.size == asset_sizes("open-graph", "og:image")[0]:
                return "og"
            if image.mode == "RGBA" and image.getchannel("A").getextrema()[0] < 255:
                return "transparent"
    if path.stem in promo_sizes():
        return "promo"
    return "image"


def verify_image(path: Path) -> dict:
    image = open_image(path)
    return {
        "kind": "image",
        "path": str(path),
        "size": list(image.size),
        "mode": image.mode,
        "bytes": path.stat().st_size,
        "issues": [],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Export file or favicon folder")
    parser.add_argument("--kind", choices=("og", "favicon", "transparent", "promo", "image"))
    parser.add_argument("--preset")
    args = parser.parse_args()
    path = args.path
    kind = args.kind or infer_kind(path)
    try:
        if kind == "og":
            report = verify_og(path)
        elif kind == "favicon":
            report = verify_favicon(path)
        elif kind == "transparent":
            report = verify_transparent(path)
        elif kind == "promo":
            report = verify_promo(path, args.preset)
        else:
            report = verify_image(path)
    except ValueError as exc:
        fail(str(exc))
        return
    report["ok"] = not report["issues"]
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
