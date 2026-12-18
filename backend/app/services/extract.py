from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError
from app.utils.validation import parse_pages


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    with pdf_document(source) as doc:
        indexes = parse_pages(options.get("pages"), doc.page_count)
        result = __import__("fitz").open()
        try:
            for index, page_index in enumerate(indexes):
                result.insert_pdf(doc, from_page=page_index, to_page=page_index)
                progress(20 + int(70 * (index + 1) / len(indexes)), "Mengekstrak halaman")
            target = output_dir / "extracted.pdf"
            result.save(target, garbage=3, deflate=True)
        finally:
            result.close()
    progress(95, "Menfinalisasi")
    return target
