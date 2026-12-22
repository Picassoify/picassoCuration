#!/usr/bin/env python3
"""picassoCuration production CLI."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from paths import fonts_dir, resolve_design, textures_dir  # noqa: E402


def fail(message: str, code: int = 1) -> None:
    print(json.dumps({"ok": False, "error": message}, indent=2))
    raise SystemExit(code)


def run_script(name: str, argv: list[str]) -> int:
    script = SCRIPTS / name
    env = dict(**{k: v for k, v in __import__("os").environ.items()})
    env["PYTHONPATH"] = str(SCRIPTS) + (__import__("os").pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    result = subprocess.run([sys.executable, str(script), *argv], cwd=str(ROOT), env=env)
    return result.returncode


def doctor() -> dict:
    issues = []
    try:
        design = resolve_design()
    except FileNotFoundError as exc:
        return {"ok": False, "root": str(ROOT), "issues": [str(exc)]}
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
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        issues.append("Pillow is not installed. Run: py -3 -m pip install -r scripts/requirements.txt")
    if not __import__("shutil").which("node"):
        issues.append("Node is missing. spec needs Node.")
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
        "root": str(ROOT),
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
            "doctor": "check Design fonts, textures, Pillow, Playwright and tools",
            "og": "compose a 1200x630 Open Graph card",
            "promo": "export thumbnails, store art and social sizes",
            "favicon": "center a mark and export favicon files",
            "transparent": "remove a flat background and keep framing",
            "spec": "read Design platform specs: spec og|favicon|play|youtube",
            "verify": "check a finished export: verify scratch/og/card.png --kind og",
        }
    }


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"help", "-h", "--help"}:
        print(json.dumps(help_payload(), indent=2))
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "doctor":
        report = doctor()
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
        design = resolve_design()
        result = subprocess.run(
            ["node", str(design / "scripts" / "design.mjs"), "spec", *rest],
            cwd=str(design),
        )
        return result.returncode
    fail(f"unknown command: {cmd}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
