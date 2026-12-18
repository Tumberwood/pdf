from __future__ import annotations

from pathlib import Path

from pptx import Presentation

from app.services.base import Progress, no_progress
from app.services.pdf_utils import clean_stem, make_zip
from app.utils.docgen import create_pdf, libreoffice_convert


def fallback(path: Path, target: Path) -> Path:
    presentation = Presentation(str(path))
    lines: list[str] = []
    for index, slide in enumerate(presentation.slides):
        lines.append(f"Slide {index + 1}")
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.strip():
                lines.append(shape.text_frame.text)
    return create_pdf(lines, target, title=clean_stem(path.name))


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    results: list[tuple[str, Path]] = []
    for index, path in enumerate(inputs):
        progress(10 + int(70 * index / len(inputs)), "Mengonversi presentasi")
        target = output_dir / f"temp_{index:03d}.pdf"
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
    return make_zip(results, output_dir, "powerpoint_to_pdf")
