"""Image lookup, cropping and placeholders for the guide cards."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .config import FONTS_DIR

EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".WEBP")


def find_image(folder: Path | None, stem: str) -> Path | None:
    """Return folder/<stem>.<ext> for the first extension that exists."""
    if folder is None:
        return None
    for ext in EXTENSIONS:
        candidate = Path(folder) / f"{stem}{ext}"
        if candidate.exists():
            return candidate
    return None


def crop_to(source: Path, size: tuple[int, int], dest: Path) -> Path:
    """Center-crop and resize without distortion (the guide shows the middle of the photo)."""
    im = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    ImageOps.fit(im, size, Image.LANCZOS, centering=(0.5, 0.5)).save(dest, "JPEG", quality=86, optimize=True)
    return dest


def _hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def placeholder(label: str, size: tuple[int, int], color: str, dest: Path) -> Path:
    """Solid tile with the image number, used until the real photo exists."""
    im = Image.new("RGB", size, _hex_rgb(color))
    draw = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype(str(FONTS_DIR / "Poppins-Bold.ttf"), int(size[1] * 0.22))
    except OSError:
        font = ImageFont.load_default()
    box = draw.textbbox((0, 0), label, font=font)
    draw.text(((size[0] - box[2]) / 2, (size[1] - box[3]) / 2 - box[1] / 2), label, font=font, fill=(255, 255, 255))
    im.save(dest, "JPEG", quality=80)
    return dest
