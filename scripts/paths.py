"""Resolve picassoDesign and keep Curation output in scratch."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def exists_dir(path: Path) -> bool:
    try:
        return path.is_dir()
    except OSError:
        return False


def resolve_design() -> Path:
    env = os.environ.get("PICASSO_DESIGN")
    if env:
        path = Path(env).expanduser().resolve()
        if not exists_dir(path):
            raise FileNotFoundError(f"Invalid PICASSO_DESIGN: {path}")
        return path
    sibling = ROOT.parent / "picassoDesign"
    if exists_dir(sibling):
        return sibling.resolve()
    here = Path.cwd().resolve()
    for _ in range(8):
        candidate = here / "picassoDesign"
        if exists_dir(candidate):
            return candidate
        if here.name == "picassoDesign" and exists_dir(here):
            return here
        if here.parent == here:
            break
        here = here.parent
    raise FileNotFoundError("picassoDesign not found. Set PICASSO_DESIGN.")


def fonts_dir() -> Path:
    return resolve_design() / "fonts"


def textures_dir() -> Path:
    return resolve_design() / "textures"


def scratch_dir(*parts: str) -> Path:
    path = ROOT.joinpath("scratch", *parts)
    path.mkdir(parents=True, exist_ok=True)
    return path
