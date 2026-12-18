from __future__ import annotations

from pathlib import Path

from docx import Document

from app.services.base import Progress, no_progress
from app.services.pdf_utils import clean_stem, make_zip
from app.utils.docgen import create_pdf, libreoffice_convert
from app.utils.errors import ToolError


def fallback(path: Path, target: Path) -> Path:
    document = Document(str(path))
    lines: list[str] = []
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            lines.append(paragraph.text)
    for table in document.tables:
        for row in table.rows:
            lines.append(" | ".join(cell.text.replace("\n", " ") for cell in row.cells))
    return create_pdf(lines, target, title=clean_stem(path.name))


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    results: list[tuple[str, Path]] = []
    for index, path in enumerate(inputs):
        target = output_dir / f"temp_{index:03d}.pdf"
        progress(10 + int(70 * index / len(inputs)), "Mengonversi dokumen")
        converted = libreoffice_convert(path, output_dir, "pdf")
        if converted and converted != target:
            converted.replace(target)
        if not (target.is_file() and target.stat().st_size):
            fallback(path, target)
        results.append((f"{clean_stem(path.name)}.pdf", target))
    progress(90, "Membuat hasil")
    if len(results) == 1:
        final = output_dir / results[0][0]
        if results[0][1] != final:
            results[0][1].replace(final)
        return final
    return make_zip(results, output_dir, "word_to_pdf")
