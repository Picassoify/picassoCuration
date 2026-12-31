#!/usr/bin/env python3
"""picassoCuration production CLI."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from specs import specs, directory, promo_sizes, favicon_sizes
from paths import fonts_dir, resolve_design, textures_dir  # noqa: E402


def fail(message: str, code: int = 1) -> None:
    print(json.dumps({"ok": False, "error": message}, indent=2))
    raise SystemExit(code)


def run_script(name: str, argv: list[str]) -> int:
    script = SCRIPTS / name
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SCRIPTS) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    if name != "make_transparent.py" and not (name=="verify.py" and any(
            argv[i:i+2] in (["--kind","transparent"], ["--kind","image"]) for i in range(len(argv)))):
        try:
            env["PICASSO_TASTE"] = str(directory().parent)
        except FileNotFoundError as exc:
            fail(str(exc))
    result = subprocess.run([sys.executable, str(script), *argv], cwd=str(ROOT), env=env)
    return result.returncode


def doctor(job=None) -> dict:
    if job not in (None, "spec", "favicon", "transparent", "verify", "promo", "og"):
        fail("doctor accepts spec, favicon, transparent, verify, promo or og")
    issues = []
    details = {"root": str(ROOT), "job": job or "all"}
    if job != "transparent":
        try:
            details["specs"] = str(directory())
            if job in (None, "favicon", "verify"):
                favicon_sizes()
            if job in (None, "promo", "verify"):
                promo_sizes()
            if job in (None, "og", "spec"):
                specs("og" if job == "og" else "")
        except (OSError, ValueError, KeyError) as exc:
            issues.append(str(exc))
    if job != "spec":
        try:
            from PIL import Image
        except ImportError:
            issues.append("Pillow missing. Install scripts/requirements.txt")
    if job in ("spec", "favicon", "transparent", "verify"):
        return {**details, "ok": not issues, "issues": issues}

    try:
        design = resolve_design()
    except FileNotFoundError as exc:
        return {**details, "ok": False, "issues": [*issues, str(exc)]}
    required_fonts = [
        "manrope/Manrope[wght].ttf",
        "newsreader/Newsreader[opsz,wght].ttf",
        "ibmplexmono/IBMPlexMono-SemiBold.ttf",
    ]
    for rel in required_fonts:
        if not (fonts_dir() / rel).is_file():
            issues.append(f"missing Design font {rel}")
    pngs = list(textures_dir().glob("*.png"))
    if len(pngs) < 8:
        issues.append("Design textures folder is missing PNG tiles")
    for name in (
        "create_og_image.py",
        "create_promo.py",
        "make_favicon.py",
        "make_transparent.py",
        "image_tools.py",
        "og_type.py",
        "og_ui.py",
        "paths.py",
        "verify.py",
    ):
        if not (SCRIPTS / name).is_file():
            issues.append(f"missing scripts/{name}")
    if job:
        return {**details, "ok": not issues, "design": str(design), "issues": issues,
                "html": "Run the full doctor for optional Chromium capture"}
    playwright = {"ok": False, "detail": "missing"}
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            browser.close()
        playwright = {"ok": True, "detail": "chromium"}
    except Exception as exc:
        issues.append(
            "Playwright Chromium is not ready. Run: py -3 -m pip install playwright && py -3 -m playwright install chromium"
        )
        playwright = {"ok": False, "detail": str(exc).splitlines()[0]}
    for rel in (
        "skills/picasso-curation/SKILL.md",
        "skills/picasso-curation/favicon.md",
        "skills/picasso-curation/og.md",
        "skills/picasso-curation/ip.md",
        "examples/og/ui/traffic.html",
    ):
        if not (ROOT / rel).is_file():
            issues.append(f"missing {rel}")
    return {
        "ok": not issues,
        **details,
        "design": str(design),
        "fonts": str(fonts_dir()),
        "textures": str(textures_dir()),
        "scratch": str(ROOT / "scratch"),
        "playwright": playwright,
        "issues": issues,
    }


def help_payload() -> dict:
    return {
        "commands": {
            "doctor": "doctor [spec|favicon|transparent|verify|promo|og]. Full doctor includes HTML capture",
            "og": "compose an Open Graph card using Taste dimensions",
            "promo": "export thumbnails, store art and social sizes",
            "favicon": "center a mark and export favicon files",
            "transparent": "remove a flat background and keep framing",
            "spec": "read Taste platform specs: spec og|favicon|play|youtube",
            "verify": "check a finished export: verify scratch/og/card.png --kind og",
        }
    }


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"help", "-h", "--help"}:
        print(json.dumps(help_payload(), indent=2))
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "doctor":
        report = doctor(*rest) if len(rest) <= 1 else fail("doctor accepts one job")
        print(json.dumps(report, indent=2))
        return 0 if report["ok"] else 1
    if cmd == "og":
        return run_script("create_og_image.py", rest)
    if cmd == "promo":
        return run_script("create_promo.py", rest)
    if cmd == "favicon":
        return run_script("make_favicon.py", rest)
    if cmd == "transparent":
        return run_script("make_transparent.py", rest)
    if cmd == "verify":
        return run_script("verify.py", rest)
    if cmd == "spec":
        try:
            print(json.dumps(specs(" ".join(rest)), indent=2))
            return 0
        except (ValueError, OSError, KeyError) as exc:
            fail(str(exc))
    fail(f"unknown command: {cmd}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
