from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    target = output_dir / "converted.pptx"
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)
    layout = presentation.slide_layouts[6]

    with pdf_document(source) as doc:
        total = doc.page_count
        if total > 150:
            raise ToolError("PDF ke PowerPoint hanya mendukung maksimal 150 halaman.", "too_many_pages")
        for index, page in enumerate(doc):
            image_path = output_dir / f"_slide_{index:04d}.png"
            page.get_pixmap(matrix=__import__("fitz").Matrix(1.6, 1.6), alpha=False).save(image_path, output="png")
            slide = presentation.slides.add_slide(layout)
            ratio = page.rect.width / page.rect.height
            slide_ratio = presentation.slide_width / presentation.slide_height
            if ratio > slide_ratio:
                width = presentation.slide_width
                height = int(width / ratio)
            else:
                height = presentation.slide_height
                width = int(height * ratio)
            slide.shapes.add_picture(
                str(image_path),
                int((presentation.slide_width - width) / 2),
                int((presentation.slide_height - height) / 2),
                width=width,
                height=height,
            )
            progress(15 + int(75 * (index + 1) / total), "Membuat slide")
    presentation.save(target)
    for temp in output_dir.glob("_slide_*.png"):
        temp.unlink(missing_ok=True)
    progress(95, "Menfinalisasi")
    return target
