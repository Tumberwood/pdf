from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.services.pdf_utils import check_pages
from app.utils.errors import ToolError
from app.utils.validation import parse_pages


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    path = inputs[0]
    angle = int(options.get("angle", 90))
    if angle not in (90, 180, 270):
        raise ToolError("Sudut putaran harus 90, 180, atau 270 derajat.", "invalid_angle")
    check_pages(inputs)
    selection = options.get("pages")

    with pdf_document(path) as doc:
        indexes = parse_pages(selection, doc.page_count)
        for page_index in indexes:
            doc[page_index].set_rotation((doc[page_index].rotation + angle) % 360)
            if (page_index + 1) % 25 == 0:
                progress(20 + int(70 * (page_index + 1) / doc.page_count), "Memutar halaman")
        target = output_dir / "rotated.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
