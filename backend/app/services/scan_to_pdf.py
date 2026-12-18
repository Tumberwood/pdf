from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from app import config
from app.services.base import Progress, no_progress
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    mode = str(options.get("mode", "grayscale")).lower()
    if mode not in {"color", "grayscale", "blackwhite"}:
        raise ToolError("Mode pindai tidak valid.", "invalid_option")
    try:
        contrast = float(options.get("contrast", 1.3))
    except (TypeError, ValueError) as exc:
        raise ToolError("Kontras tidak valid.", "invalid_option") from exc
    if not 0.5 <= contrast <= 3:
        raise ToolError("Kontras harus antara 0,5 dan 3.", "invalid_option")

    pages: list[Image.Image] = []
    for index, path in enumerate(inputs):
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened)
            if image.width * image.height > config.MAX_IMAGE_PIXELS:
                raise ToolError(f"Gambar {path.name} terlalu besar.", "image_too_large")
            image = image.convert("RGB")
            image = ImageEnhance.Contrast(image).enhance(contrast)
            if mode != "color":
                image = ImageOps.grayscale(image)
                if mode == "blackwhite":
                    image = image.point(lambda value: 255 if value > 165 else 0)
                image = image.filter(ImageFilter.MedianFilter(3)).convert("RGB")
            pages.append(image)
        progress(15 + int(70 * (index + 1) / len(inputs)), "Memproses hasil pindai")

    target = output_dir / "scan.pdf"
    pages[0].save(target, "PDF", save_all=True, append_images=pages[1:], resolution=200)
    progress(95, "Menfinalisasi")
    return target
