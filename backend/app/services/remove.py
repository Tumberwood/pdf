from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError
from app.utils.validation import parse_pages


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    with pdf_document(source) as doc:
        total = doc.page_count
        indexes = parse_pages(options.get("pages"), total)
        if len(indexes) == total:
            raise ToolError("Tidak boleh menghapus semua halaman.", "invalid_pages")
        for index in reversed(indexes):
            doc.delete_page(index)
        target = output_dir / "removed.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
