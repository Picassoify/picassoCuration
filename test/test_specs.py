"""Cross-layer checks with isolated spec edits and no dependency on a global install."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "picassoTaste" / "skills" / "picasso-taste" / "specs"


@unittest.skipUnless(SOURCE.is_dir(), "requires adjacent Taste checkout")
class Exports(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.specs = self.home / "skills" / "picasso-taste" / "specs"
        shutil.copytree(SOURCE, self.specs)
        self.env = dict(os.environ, PICASSO_TASTE=str(self.home), PICASSO_DESIGN=str(self.home / "absent"))

    def cli(self, *args, status=0):
        proc = subprocess.run([sys.executable, ROOT / "src/cli.py", *args], cwd=self.home,
                              capture_output=True, text=True, env=self.env)
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        return proc.stdout

    def edit(self, name, kind, field, value):
        file = self.specs / (name + ".json")
        data = json.loads(file.read_text(encoding="utf-8"))
        next(r for r in data["assets"] if r["type"] == kind)[field] = value
        file.write_text(json.dumps(data), encoding="utf-8")

    def test_aliases_and_favicon_without_design(self):
        self.assertEqual(len(json.loads(self.cli("spec"))), 7)
        for key, expected in [("og","open-graph"), ("ios","apple-app-store"), ("cws","chrome-web-store")]:
            self.assertEqual(json.loads(self.cli("spec",key))[0]["file"], expected+".json")
        self.cli("spec", "../", status=1)
        self.assertTrue(json.loads(self.cli("doctor","favicon"))["ok"])
        self.edit("favicon","apple-touch-icon","size","184x184")
        mark = self.home / "mark.png"
        img = Image.new("RGBA",(100,100))
        ImageDraw.Draw(img).rectangle((20,10,80,90), fill="red")
        img.save(mark)
        out = self.home / "icons"
        self.cli("favicon", mark, "-d", out)
        proof = json.loads(self.cli("verify",out, "--kind","favicon"))
        self.assertEqual(proof["files"]["apple-touch-icon.png"]["size"], [184,184])
        self.assertEqual(proof["files"]["favicon.ico"]["sizes"], [[16,16],[32,32],[48,48]])

    def test_promo_reacts_to_taste_and_rejects_stale_output(self):
        self.assertEqual(len(self.cli("promo","--list-presets").splitlines()),14)
        self.edit("chrome-web-store","small promo tile","size","444x282")
        art = self.home / "mark.png"
        Image.new("RGB",(64,64), "blue").save(art)
        self.cli("promo","--art",art,"--preset","cws-promo-tile","-d",self.home)
        output = self.home / "cws-promo-tile.png"
        self.assertEqual(json.loads(self.cli("verify",output))["size"], [444,282])
        self.edit("chrome-web-store","small promo tile","size","440x280")
        self.assertFalse(json.loads(self.cli("verify",output,status=1))["ok"])

    @unittest.skipUnless((ROOT.parent / "picassoDesign").is_dir(), "requires local Design fonts")
    def test_open_graph_uses_changed_recommendation(self):
        self.env["PICASSO_DESIGN"] = str(ROOT.parent / "picassoDesign")
        self.edit("open-graph","og:image","recommended","1240x660")
        output = self.home / "card.png"
        self.cli("og","--brand","Fieldnotes","--title","Night routes","-o",output)
        self.assertEqual(json.loads(self.cli("verify",output,"--kind","og"))["size"], [1240,660])
