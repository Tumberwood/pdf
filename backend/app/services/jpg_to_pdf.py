from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

from app import config
from app.services.base import Progress, no_progress
from app.utils.errors import ToolError

A4_PX = (595, 842)


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    page_size = str(options.get("pageSize", "a4")).lower()
    orientation = str(options.get("orientation", "auto")).lower()
    if page_size not in {"a4", "fit"} or orientation not in {"auto", "portrait", "landscape"}:
        raise ToolError("Pengaturan halaman tidak valid.", "invalid_option")

    pages: list[Image.Image] = []
    for index, path in enumerate(inputs):
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened)
            if image.width * image.height > config.MAX_IMAGE_PIXELS:
                raise ToolError(f"Gambar {path.name} terlalu besar.", "image_too_large")
            image = image.convert("RGB")
            pages.append(image.copy())
        progress(10 + int(60 * (index + 1) / len(inputs)), "Menyiapkan gambar")

    target = output_dir / "images.pdf"
    converted: list[Image.Image] = []
    for index, image in enumerate(pages):
        landscape = image.width > image.height
        if orientation == "portrait":
            landscape = False
        elif orientation == "landscape":
            landscape = True
        size = A4_PX[::-1] if landscape else A4_PX
        if page_size == "a4":
            canvas = Image.new("RGB", size, "white")
            copy = image.copy()
            copy.thumbnail((size[0] - 24, size[1] - 24), Image.Resampling.LANCZOS)
            canvas.paste(copy, ((size[0] - copy.width) // 2, (size[1] - copy.height) // 2))
            converted.append(canvas)
        else:
            converted.append(image)
        progress(70 + int(20 * (index + 1) / len(pages)), "Menyusun halaman")

    converted[0].save(
        target,
        "PDF",
        save_all=True,
        append_images=converted[1:],
        resolution=150,
    )
    progress(95, "Menfinalisasi")
    return target
