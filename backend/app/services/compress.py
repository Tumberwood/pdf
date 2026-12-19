from __future__ import annotations

import shutil
from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

LEVELS = {
    "40": (72, 45),
    "60": (110, 65),
    "80": (160, 82),
    # Alias lama tetap diterima agar job lama tidak gagal.
    "low": (72, 45),
    "medium": (110, 65),
    "high": (160, 82),
}


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    level = str(options.get("level", "medium")).lower()
    if level not in LEVELS:
        raise ToolError("Level kompresi tidak valid.", "invalid_option")
    dpi, quality = LEVELS[level]
    source = inputs[0]
    target = output_dir / "compressed.pdf"

    with pdf_document(source) as doc:
        total = doc.page_count
        replaced: set[int] = set()
        for index, page in enumerate(doc):
            for image in page.get_images(full=True):
                xref = image[0]
                if xref in replaced:
                    continue
                replaced.add(xref)
                try:
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n - pix.alpha > 3:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    scale = min(1.0, dpi / 96)
                    if pix.width * scale >= 32 and pix.height * scale >= 32 and scale < 0.99:
                        pix = fitz.Pixmap(pix, fitz.Matrix(scale, scale))
                    page.replace_image(xref, stream=pix.tobytes("jpeg", jpg_quality=quality))
                except Exception:
                    continue
            if (index + 1) % 10 == 0 or index + 1 == total:
                progress(15 + int(75 * (index + 1) / total), "Mengompres halaman")
        doc.save(target, garbage=4, deflate=True, clean=True, deflate_images=True)
    progress(95, "Menfinalisasi")

    if target.stat().st_size >= source.stat().st_size:
        shutil.copyfile(source, target)
    return target
