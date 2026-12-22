#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "src" / "cli.py"
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from paths import resolve_design  # noqa: E402


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )


class CurationTests(unittest.TestCase):
    def test_doctor_passes(self):
        result = run_cli("doctor")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertTrue(Path(payload["design"]).joinpath("catalog", "index.json").is_file())

    def test_og_card_is_1200_by_630(self):
        out = ROOT / "scratch" / "og" / "test-card.png"
        result = run_cli(
            "og",
            "--brand",
            "Fieldnotes",
            "--title",
            "Plan a hike with friends",
            "--subtitle",
            "Compare routes and save one map.",
            "-o",
            str(out),
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        with Image.open(out) as image:
            self.assertEqual(image.size, (1200, 630))
            self.assertEqual(image.mode, "RGB")

    def test_family_system_uses_design_manrope(self):
        out = ROOT / "scratch" / "og" / "system-card.png"
        result = run_cli(
            "og",
            "--brand",
            "Fieldnotes",
            "--title",
            "Plan a hike with friends",
            "--family",
            "system",
            "-o",
            str(out),
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        with Image.open(out) as image:
            self.assertEqual(image.size, (1200, 630))

    def test_favicon_exports_required_sizes(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "mark.png"
            image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            draw.ellipse((48, 48, 208, 208), fill=(20, 90, 70, 255))
            image.save(source)
            out_dir = ROOT / "scratch" / "favicon-test"
            result = run_cli("favicon", str(source), "-d", str(out_dir))
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            keyed = Path(tmp) / "keyed.png"
            plate = Image.new("RGB", (256, 256), (0, 255, 0))
            ImageDraw.Draw(plate).ellipse((48, 48, 208, 208), fill=(20, 90, 70))
            plate.save(keyed)
            keyed_dir = ROOT / "scratch" / "favicon-keyed"
            keyed_result = run_cli("favicon", str(keyed), "-d", str(keyed_dir), "--bg", "00FF00")
            self.assertEqual(keyed_result.returncode, 0, keyed_result.stderr + keyed_result.stdout)
            for name, size in (
                ("favicon-16x16.png", (16, 16)),
                ("favicon-32x32.png", (32, 32)),
                ("apple-touch-icon.png", (180, 180)),
                ("favicon-master.png", (512, 512)),
            ):
                with Image.open(out_dir / name) as exported:
                    self.assertEqual(exported.size, size)
            self.assertTrue((out_dir / "favicon.ico").is_file())

    def test_transparent_keeps_canvas(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "ip.png"
            image = Image.new("RGB", (120, 80), (0, 255, 0))
            draw = ImageDraw.Draw(image)
            draw.rectangle((30, 20, 90, 60), fill=(20, 40, 80))
            image.save(source)
            out = ROOT / "scratch" / "transparent" / "ip-transparent.png"
            result = run_cli("transparent", str(source), "-o", str(out), "--bg", "00FF00")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            with Image.open(out) as exported:
                self.assertEqual(exported.size, (120, 80))
                self.assertEqual(exported.mode, "RGBA")
                self.assertEqual(exported.getpixel((0, 0))[3], 0)
                self.assertGreater(exported.getpixel((60, 40))[3], 200)

    def test_design_spec_og(self):
        result = run_cli("spec", "og")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        payload = json.loads(result.stdout)
        self.assertEqual([item["file"] for item in payload], ["open-graph.json"])
        self.assertTrue(any("1200x630" in json.dumps(item) for item in payload))

    def test_invalid_design_env_fails(self):
        env = dict(**{k: v for k, v in __import__("os").environ.items()})
        env["PICASSO_DESIGN"] = str(ROOT / "missing-design")
        result = subprocess.run(
            [sys.executable, str(CLI), "doctor"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid PICASSO_DESIGN", result.stdout + result.stderr)

    def test_html_og_capture_is_1200_by_630(self):
        out = ROOT / "scratch" / "og" / "dashboard.png"
        result = run_cli(
            "og",
            "--ui",
            str(ROOT / "examples" / "og" / "ui" / "traffic.html"),
            "--ui-mode",
            "exact",
            "-o",
            str(out),
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        with Image.open(out) as image:
            self.assertEqual(image.size, (1200, 630))
            self.assertEqual(image.mode, "RGB")

    def test_verify_accepts_exports_and_rejects_wrong_size(self):
        card = ROOT / "scratch" / "og" / "test-card.png"
        if not card.is_file():
            built = run_cli(
                "og",
                "--brand",
                "Fieldnotes",
                "--title",
                "Plan a hike with friends",
                "-o",
                str(card),
            )
            self.assertEqual(built.returncode, 0, built.stderr + built.stdout)
        ok = run_cli("verify", str(card), "--kind", "og")
        self.assertEqual(ok.returncode, 0, ok.stderr + ok.stdout)
        self.assertTrue(json.loads(ok.stdout)["ok"])
        fav_dir = ROOT / "scratch" / "favicon-test"
        if not (fav_dir / "favicon.ico").is_file():
            with tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / "mark.png"
                image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
                draw = ImageDraw.Draw(image)
                draw.ellipse((48, 48, 208, 208), fill=(20, 90, 70, 255))
                image.save(source)
                built = run_cli("favicon", str(source), "-d", str(fav_dir))
                self.assertEqual(built.returncode, 0, built.stderr + built.stdout)
        favicon = run_cli("verify", str(fav_dir), "--kind", "favicon")
        self.assertEqual(favicon.returncode, 0, favicon.stderr + favicon.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.png"
            Image.new("RGB", (100, 100), (0, 0, 0)).save(bad)
            rejected = run_cli("verify", str(bad), "--kind", "og")
            self.assertNotEqual(rejected.returncode, 0)

    def test_promo_thumb_is_1280_by_720(self):
        out_dir = ROOT / "scratch" / "promo"
        result = run_cli(
            "promo",
            "--preset",
            "thumb-16-9",
            "--brand",
            "Fieldnotes",
            "--title",
            "Night routes",
            "-d",
            str(out_dir),
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        checked = run_cli("verify", str(out_dir / "thumb-16-9.png"), "--kind", "promo")
        self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)

    def test_design_library_is_sibling(self):
        self.assertEqual(resolve_design().name, "picassoDesign")


if __name__ == "__main__":
    unittest.main()
