from __future__ import annotations

from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    text = str(options.get("text", "")).strip()[:120]
    if not text:
        raise ToolError("Masukkan teks tanda air.", "missing_text")
    try:
        font_size = int(options.get("fontSize", 48))
        opacity = float(options.get("opacity", 0.2))
    except (TypeError, ValueError) as exc:
        raise ToolError("Ukuran atau opasitas tidak valid.", "invalid_option") from exc
    if font_size < 8 or font_size > 200 or not 0.02 <= opacity <= 1:
        raise ToolError("Ukuran atau opasitas di luar rentang.", "invalid_option")
    angle = int(options.get("angle", 45))
    if angle not in (0, 45, 90, 135, 180, 270):
        raise ToolError("Sudut tanda air tidak valid.", "invalid_option")

    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        for index, page in enumerate(doc):
            rect = page.rect
            width = fitz.get_text_length(text, fontname="helv", fontsize=font_size)
            center = fitz.Point(rect.width / 2 - width / 2, rect.height / 2 + font_size / 3)
            if angle:
                matrix = fitz.Matrix(angle)
                morph = (fitz.Point(rect.width / 2, rect.height / 2), matrix)
                point = fitz.Point(rect.width / 2 - width / 2, rect.height / 2 + font_size / 3)
            else:
                morph = None
                point = center
            page.insert_text(
                point,
                text,
                fontname="helv",
                fontsize=font_size,
                color=(0.35, 0.38, 0.55),
                fill_opacity=opacity,
                morph=morph,
                overlay=True,
            )
            if (index + 1) % 10 == 0:
                progress(20 + int(70 * (index + 1) / total), "Menambahkan tanda air")
        target = output_dir / "watermarked.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
