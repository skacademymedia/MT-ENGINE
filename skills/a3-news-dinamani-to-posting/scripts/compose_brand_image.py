"""Template-locked Tamil image composition with explicit safe-zone manifests."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features


class RenderError(ValueError):
    pass


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    right: int
    bottom: int


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> str:
    paragraphs = text.splitlines()
    result: list[str] = []
    for paragraph in paragraphs:
        words = paragraph.split()
        if not words:
            result.append("")
            continue
        line = words[0]
        if draw.textbbox((0, 0), line, font=font)[2] > max_width:
            raise RenderError("one unbreakable text segment is wider than the safe zone")
        for word in words[1:]:
            candidate = f"{line} {word}"
            if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
                line = candidate
            else:
                result.append(line)
                line = word
                if draw.textbbox((0, 0), line, font=font)[2] > max_width:
                    raise RenderError("one unbreakable text segment is wider than the safe zone")
        result.append(line)
    return "\n".join(result)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _overlaps(first: Box, second: Box) -> bool:
    return first.left < second.right and second.left < first.right and first.top < second.bottom and second.top < first.bottom


def render(template: Path, output: Path, expected_sha256: str, expected_size: tuple[int, int],
           safe_box: Box, tamil_font: Path, headline: str, supporting_text: str,
           font_size: int = 42, minimum_font_size: int = 30,
           protected_boxes: tuple[Box, ...] = ()) -> None:
    if not features.check("raqm"):
        raise RenderError("Pillow RAQM/HarfBuzz/FriBidi support is required")
    if supporting_text.strip():
        raise RenderError("image artwork permits a headline only; supporting text belongs in the caption")
    if not headline.strip():
        raise RenderError("a nonempty Tamil headline is required")
    if sha256_file(template) != expected_sha256:
        raise RenderError("template SHA-256 does not match approved manifest")
    with Image.open(template) as source:
        source.load()
        if source.format != "PNG" or source.size != expected_size or source.width != source.height:
            raise RenderError("template must be the verified square PNG with approved dimensions")
        image = source.convert("RGBA")
    if not (0 <= safe_box.left < safe_box.right <= image.width and 0 <= safe_box.top < safe_box.bottom <= image.height):
        raise RenderError("safe zone is outside template bounds")
    for protected in protected_boxes:
        if not (0 <= protected.left < protected.right <= image.width and 0 <= protected.top < protected.bottom <= image.height):
            raise RenderError("protected region is outside template bounds")
        if _overlaps(safe_box, protected):
            raise RenderError("text safe zone overlaps a protected brand region")
    source_text = headline.strip()
    draw = ImageDraw.Draw(image)
    chosen = None
    for size in range(font_size, minimum_font_size - 1, -1):
        font = ImageFont.truetype(str(tamil_font), size, layout_engine=ImageFont.Layout.RAQM)
        text = _wrap(draw, source_text, font, safe_box.right - safe_box.left)
        if len(text.splitlines()) > 8:
            continue
        box = draw.multiline_textbbox((0, 0), text, font=font, spacing=max(5, size // 5), align="center")
        if box[2] - box[0] <= safe_box.right - safe_box.left and box[3] - box[1] <= safe_box.bottom - safe_box.top:
            chosen = (font, box)
            break
    if chosen is None:
        raise RenderError("text does not fit safe zone at approved minimum font size; shorten copy upstream")
    font, bbox = chosen
    x = safe_box.left + ((safe_box.right - safe_box.left) - (bbox[2] - bbox[0])) // 2 - bbox[0]
    y = safe_box.top + ((safe_box.bottom - safe_box.top) - (bbox[3] - bbox[1])) // 2 - bbox[1]
    draw.multiline_text((x, y), text, font=font, fill=(255, 255, 255, 255), spacing=max(5, font.size // 5), align="center")
    output.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(output, format="PNG", optimize=True)
