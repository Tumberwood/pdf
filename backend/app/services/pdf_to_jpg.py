from __future__ import annotations

from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.services.pdf_utils import clean_stem, make_zip
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    try:
        dpi = int(options.get("dpi", 150))
    except (TypeError, ValueError) as exc:
        raise ToolError("Resolusi tidak valid.", "invalid_option") from exc
    if dpi < 72 or dpi > 300:
        raise ToolError("Resolusi harus antara 72 dan 300 DPI.", "invalid_option")

    source = inputs[0]
    images: list[tuple[str, Path]] = []
    with pdf_document(source) as doc:
        total = doc.page_count
        if total > 100:
            raise ToolError("PDF ke JPG hanya mendukung maksimal 100 halaman.", "too_many_pages")
        zoom = dpi / 72
        for index, page in enumerate(doc):
            target = output_dir / f"_page_{index + 1:04d}.jpg"
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
            pix.save(target, output="jpeg", jpg_quality=90)
            images.append((f"{clean_stem(source.name)}_page_{index + 1:03d}.jpg", target))
            progress(15 + int(75 * (index + 1) / total), "Merender halaman")
    if len(images) == 1:
        final = output_dir / images[0][0]
        images[0][1].replace(final)
        return final
    return make_zip(images, output_dir, f"{clean_stem(source.name)}_jpg")
