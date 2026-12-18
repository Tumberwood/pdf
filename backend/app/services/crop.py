from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

KEYS = {"top": "top", "bottom": "bottom", "left": "left", "right": "right"}


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    margins: dict[str, float] = {}
    for side in KEYS:
        try:
            value = float(options.get(side, 0) or 0)
        except (TypeError, ValueError) as exc:
            raise ToolError(f"Margin {side} tidak valid.", "invalid_option") from exc
        if value < 0 or value > 500:
            raise ToolError("Margin harus antara 0 dan 500 poin.", "invalid_option")
        margins[side] = value

    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        changed = 0
        for index, page in enumerate(doc):
            rect = page.cropbox
            width = rect.width - margins["left"] - margins["right"]
            height = rect.height - margins["top"] - margins["bottom"]
            if width < 20 or height < 20:
                raise ToolError("Margin terlalu besar sehingga halaman menjadi kosong.", "invalid_option")
            page.set_cropbox(
                fitz_rect(rect.x0 + margins["left"], rect.y0 + margins["top"], width, height)
            )
            changed += 1
            if (index + 1) % 10 == 0:
                progress(20 + int(70 * (index + 1) / total), "Memotong halaman")
        target = output_dir / "cropped.pdf"
        doc.save(target, garbage=3, deflate=True)
    if not changed:
        raise ToolError("Tidak ada halaman untuk dipotong.", "empty_pdf")
    progress(95, "Menfinalisasi")
    return target


def fitz_rect(x: float, y: float, width: float, height: float):
    import fitz

    return fitz.Rect(x, y, x + width, y + height)
