"""Read the Taste skill's platform data without starting Node or a browser."""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def directory() -> Path:
    override = os.getenv("PICASSO_TASTE")
    if override:
        sources = [Path(override).expanduser()]
    else:
        sources = [ROOT.parent / "picassoTaste"]
        for base in dict.fromkeys([Path.cwd(), ROOT, ROOT.parent]):
            sources.extend(base / folder for folder in (".cursor", ".agents", "projectPicasso"))
    for source in sources:
        for base in (source / "skills" / "picasso-taste", source / "picasso-taste", source):
            candidate = base / "specs"
            if (candidate / "exports.json").is_file():
                return candidate.resolve()
    raise FileNotFoundError("Taste specs missing. Run node projectPicasso install curation in the workspace or set PICASSO_TASTE to the Taste repo or installed skill.")


@lru_cache(maxsize=16)
def read(file: Path):
    return json.loads(file.read_text(encoding="utf-8"))


def specs(query: str = "") -> list[dict]:
    root = directory()
    files = sorted(f.stem for f in root.glob("*.json") if f.stem != "exports")
    key = "-".join(query.lower().strip().removesuffix(".json").split())
    key = read(root / "exports.json")["aliases"].get(key, key)
    hits = [key] if key in files else [f for f in files if f.startswith(key)]
    if not hits and len(key) >= 4:
        hits = [f for f in files if key in f]
    if not hits:
        raise ValueError(f"No Taste spec matched: {query}")
    paths = [root / (hit + ".json") for hit in hits]
    return [{"file": f.name, "abs": str(f), "spec": read(f)} for f in paths]


def dimensions(value: str) -> tuple[int, int]:
    if not isinstance(value, str) or not re.fullmatch(r"[1-9]\d*x[1-9]\d*", value):
        raise ValueError(f"Invalid Taste dimensions: {value!r}")
    width, height = map(int, value.split("x"))
    return width, height


def asset_sizes(platform, kind):
    data = read(directory() / (platform + ".json"))
    rows = [asset for asset in data["assets"] if asset["type"] == kind]
    if len(rows) != 1:
        raise ValueError(f"Expected one {kind} in Taste {platform}")
    row = rows[0]
    raw = row.get("recommended", row.get("size", row.get("sizes")))
    return [dimensions(size) for size in (raw if isinstance(raw, list) else [raw])]


def promo_sizes():
    recipes = read(directory() / "exports.json")["promo"]
    return {key: dimensions(value) if isinstance(value, str) else asset_sizes(value["from"], value["type"])[0]
            for key, value in recipes.items()}


def favicon_sizes():
    ico = sorted(asset_sizes("favicon", "favicon.ico"))
    touch = asset_sizes("favicon", "apple-touch-icon")[0]
    master = max(asset_sizes("favicon", "png icon"))
    if len(ico) < 2 or any(w != h for w, h in [*ico, touch, master]):
        raise ValueError("Taste favicon exports require square sizes and at least two ICO sizes")
    return ico, touch[0], master[0]
