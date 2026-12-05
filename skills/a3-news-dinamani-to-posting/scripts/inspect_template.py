"""Verify a downloaded template and make a coordinate-grid preview for manual safe-zone measurement."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from drive_adapter import TEMPLATE_MANIFEST, DriveError


def inspect_template(brand: str, source: Path, preview: Path, grid_step: int = 100) -> dict:
    if brand not in TEMPLATE_MANIFEST:
        raise DriveError("Unknown template brand")
    manifest = TEMPLATE_MANIFEST[brand]
    payload = source.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != manifest["sha256"]:
        raise DriveError("Template bytes do not match owner-supplied SHA-256")
    with Image.open(source) as image:
        image.verify()
    with Image.open(source) as image:
        if image.format != "PNG" or image.size != manifest["size"]:
            raise DriveError("Template type/dimensions differ from the verified manifest")
        grid = image.convert("RGBA")
    draw = ImageDraw.Draw(grid, "RGBA")
    label_font = ImageFont.load_default()
    for x in range(0, grid.width, grid_step):
        draw.line((x, 0, x, grid.height), fill=(255, 0, 255, 100), width=1)
        draw.text((x + 2, 2), str(x), font=label_font, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    for y in range(0, grid.height, grid_step):
        draw.line((0, y, grid.width, y), fill=(255, 0, 255, 100), width=1)
        draw.text((2, y + 2), str(y), font=label_font, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    preview.parent.mkdir(parents=True, exist_ok=True)
    grid.save(preview, format="PNG")
    return {
        "brand": brand,
        "file_id": manifest["file_id"],
        "sha256": digest,
        "width": grid.width,
        "height": grid.height,
        "grid_step": grid_step,
        "safe_area": None,
        "safe_area_status": "MEASURE_VISUALLY_FROM_GRID_PREVIEW",
        "preview": str(preview),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--brand", required=True, choices=tuple(TEMPLATE_MANIFEST))
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--preview", required=True, type=Path)
    parser.add_argument("--grid-step", type=int, default=100)
    args = parser.parse_args()
    if not 25 <= args.grid_step <= 300:
        parser.error("--grid-step must be between 25 and 300 pixels")
    print(json.dumps(inspect_template(args.brand, args.source, args.preview, args.grid_step), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
