from __future__ import annotations

from pathlib import Path

from docx import Document

from app.services.base import Progress, no_progress, pdf_document
from app.utils.docgen import create_pdf  # noqa: F401 - keeps font registration consistent
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    target = output_dir / "converted.docx"
    progress(20, "Menganalisis PDF")
    try:
        from pdf2docx import Converter

        converter = Converter(str(source))
        try:
            converter.convert(str(target), start=0, end=None)
        finally:
            converter.close()
        if target.is_file() and target.stat().st_size > 0:
            progress(95, "Menfinalisasi")
            return target
    except Exception:
        pass

    progress(50, "Mengambil teks sebagai cadangan")
    document = Document()
    with pdf_document(source) as doc:
        total = doc.page_count
        for index, page in enumerate(doc):
            document.add_paragraph(page.get_text("text"))
            if (index + 1) % 10 == 0:
                progress(50 + int(40 * (index + 1) / total), "Mengambil teks")
    document.save(target)
    progress(95, "Menfinalisasi")
    return target
