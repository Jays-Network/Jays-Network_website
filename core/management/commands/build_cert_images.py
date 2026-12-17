"""Build the protected, watermarked, low-resolution certificate images.

Originals go in  CERT_PRIVATE_DIR/originals/<slug>.(jpg|png)   (never committed, never public)
Web copies are written to CERT_PRIVATE_DIR/web/<slug>.jpg and served by core.views.certificate_image.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1000          # web copies are deliberately smaller than the originals
TEXT = "JAYS-NETWORK.COM  //  VIEW ONLY"


def watermark(im: Image.Image) -> Image.Image:
    im = im.convert("RGB")
    im.thumbnail((WIDTH, WIDTH))
    w, h = im.size
    layer = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    font = ImageFont.load_default(size=max(18, w // 38))
    d = ImageDraw.Draw(layer)
    step_x, step_y = int(w * 0.62), int(h * 0.16)
    for row, y in enumerate(range(0, h * 2, step_y)):
        for x in range(-step_x, w * 2, step_x):
            d.text((x + (row % 2) * step_x // 2, y), TEXT, font=font, fill=(10, 80, 110, 70))
    layer = layer.rotate(28, resample=Image.BICUBIC).crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


class Command(BaseCommand):
    help = "Create watermarked web copies of the certificate originals."

    def handle(self, *args, **opts):
        root = Path(settings.CERT_PRIVATE_DIR)
        src, out = root / "originals", root / "web"
        if not src.is_dir():
            self.stdout.write(f"No originals directory at {src}; nothing to do.")
            return
        out.mkdir(parents=True, exist_ok=True)
        n = 0
        for f in sorted(src.iterdir()):
            if f.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                continue
            with Image.open(f) as im:
                watermark(im).save(out / f"{f.stem}.jpg", quality=72)
            n += 1
        for d in (root, src, out):
            d.chmod(0o750)
        self.stdout.write(f"Built {n} protected certificate images in {out}")
