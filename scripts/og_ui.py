"""Local, static UI captures and screenshot placement for Open Graph cards."""

from __future__ import annotations

import io
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from image_tools import load_rgba

from specs import asset_sizes

WIDTH, HEIGHT = asset_sizes("open-graph", "og:image")[0]
VIEWPORTS = {"exact": (WIDTH, HEIGHT), "inset": (WIDTH - 120, HEIGHT - 120),
             "split": ((WIDTH - 160) // 2, HEIGHT - 150)}
ASSET_TYPES = {".css", ".jpg", ".jpeg", ".png", ".webp", ".svg", ".woff", ".woff2", ".ttf", ".otf"}


def capture_html(path: Path, size: tuple[int, int]) -> Image.Image:
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError as exc:
        raise ValueError(
            "HTML capture needs Playwright and Chromium. Run: py -3 -m pip install playwright && py -3 -m playwright install chromium"
        ) from exc

    root = path.resolve().parent
    origin = "https://preview.invalid/"
    missing = []

    def serve(route):
        url = route.request.url
        if url == origin:
            return route.fulfill(path=str(path), content_type="text/html; charset=utf-8")
        name = unquote(urlsplit(url).path).lstrip("/")
        if not url.startswith(origin) or "\\" in name or ":" in name or ".." in Path(name).parts:
            missing.append("external asset")
            return route.abort()
        asset = (root / name).resolve()
        if asset.is_relative_to(root) and asset.suffix.lower() in ASSET_TYPES and asset.is_file():
            return route.fulfill(path=str(asset))
        if name != "favicon.ico":
            missing.append(name or "remote resource")
        route.abort()

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": size[0], "height": size[1]},
                                    device_scale_factor=1, java_script_enabled=False,
                                    service_workers="block", reduced_motion="reduce")
            page.route("**/*", serve)
            page.goto(origin, wait_until="load", timeout=15000)
            page.evaluate("document.fonts.ready")
            data = page.screenshot(animations="disabled", timeout=15000)
            browser.close()
    except Error as exc:
        raise ValueError(f"HTML capture failed. Check Playwright Chromium installation. {str(exc).splitlines()[0]}") from exc
    if missing:
        raise ValueError(f"Missing or blocked UI asset: {missing[0]}. Keep assets beside the HTML or below it.")
    with Image.open(io.BytesIO(data)) as image:
        return image.convert("RGBA")


def place_ui(base: Image.Image, path: Path, mode: str) -> None:
    size = VIEWPORTS[mode]
    if not path.is_file():
        raise ValueError(f"UI file not found: {path}")
    if path.suffix.lower() in (".html", ".htm"):
        ui = capture_html(path, size)
    else:
        ui = load_rgba(path)
    if not ui.getbbox():
        raise ValueError("Empty UI image")
    if mode == "exact":
        if ui.size != size or ui.getchannel("A").getextrema()[0] != 255:
            raise ValueError(f"Exact mode needs an opaque {WIDTH}x{HEIGHT} screenshot. Use --ui-mode inset to fit other sizes.")
        base.paste(ui)
        return
    ui.thumbnail(size, Image.Resampling.LANCZOS)
    x = (base.width - ui.width) // 2 if mode == "inset" else base.width - 60 - (size[0] + ui.width) // 2
    y = (base.height - ui.height) // 2
    mask = Image.new("L", ui.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, ui.width - 1, ui.height - 1), radius=14, fill=255)
    ui.putalpha(ImageChops.multiply(mask, ui.getchannel("A")))
    shadow = Image.new("L", base.size)
    shadow.paste(ui.getchannel("A"), (x, y + 7))
    base.paste((0, 0, 0, 255), mask=shadow.filter(ImageFilter.GaussianBlur(12)).point(lambda a: a // 6))
    base.alpha_composite(ui, (x, y))
