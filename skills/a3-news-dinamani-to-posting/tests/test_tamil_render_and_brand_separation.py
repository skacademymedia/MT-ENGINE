import hashlib
import sys
from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compose_brand_image import Box, RenderError, render


FONT = Path("/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf")


@unittest.skipUnless(FONT.is_file(), "system Noto Sans Tamil font is unavailable")
class RenderTests(unittest.TestCase):
    def test_tamil_renders_inside_fixture_safe_zone(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "fixture-template.png"
            out = Path(directory) / "out.png"
            Image.new("RGB", (600, 600), (10, 30, 80)).save(base)
            digest = hashlib.sha256(base.read_bytes()).hexdigest()
            render(base, out, digest, (600, 600), Box(80, 120, 520, 450), FONT,
                   "தமிழ் செய்தி", "", 38, 28)
            with Image.open(base) as original:
                original = original.convert("RGB")
            with Image.open(out) as image:
                image = image.convert("RGB")
                self.assertEqual(image.size, (600, 600))
                diff = ImageChops.difference(image, original)
                self.assertIsNotNone(diff.crop((80, 120, 520, 450)).getbbox())
                self.assertIsNone(diff.crop((0, 0, 80, 600)).getbbox())
                self.assertIsNone(diff.crop((520, 0, 600, 600)).getbbox())
                self.assertIsNone(diff.crop((80, 0, 520, 120)).getbbox())
                self.assertIsNone(diff.crop((80, 450, 520, 600)).getbbox())

    def test_template_hash_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "fixture.png"
            Image.new("RGB", (600, 600), "navy").save(base)
            with self.assertRaises(RenderError):
                render(base, Path(directory) / "out.png", "wrong", (600, 600),
                       Box(50, 50, 550, 500), FONT, "தமிழ்", "சோதனை")

    def test_supporting_text_is_rejected_from_headline_only_image(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "fixture.png"
            Image.new("RGB", (600, 600), "navy").save(base)
            digest = hashlib.sha256(base.read_bytes()).hexdigest()
            with self.assertRaisesRegex(RenderError, "headline only"):
                render(base, Path(directory) / "out.png", digest, (600, 600),
                       Box(50, 50, 550, 500), FONT, "தமிழ் தலைப்பு", "விரிவான விளக்கம்")

    def test_safe_zone_cannot_overlap_protected_region(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "fixture.png"
            Image.new("RGB", (600, 600), "navy").save(base)
            digest = hashlib.sha256(base.read_bytes()).hexdigest()
            with self.assertRaisesRegex(RenderError, "overlaps a protected"):
                render(base, Path(directory) / "out.png", digest, (600, 600), Box(40, 40, 300, 300), FONT,
                       "தமிழ்", "", protected_boxes=(Box(250, 250, 450, 450),))

    def test_overlong_copy_fails_instead_of_tiny_text(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "fixture.png"
            Image.new("RGB", (400, 400), "navy").save(base)
            digest = hashlib.sha256(base.read_bytes()).hexdigest()
            with self.assertRaises(RenderError):
                render(base, Path(directory) / "out.png", digest, (400, 400),
                       Box(20, 20, 380, 100), FONT, "தமிழ் " * 50, "உரை " * 50, 38, 36)


if __name__ == "__main__":
    unittest.main()
