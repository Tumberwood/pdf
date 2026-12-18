from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    target = output_dir / "optimized.pdf"
    with pdf_document(inputs[0]) as doc:
        if hasattr(doc, "subset_fonts"):
            try:
                doc.subset_fonts()
            except Exception:
                pass
        progress(35, "Membersihkan struktur")
        doc.save(
            target,
            garbage=4,
            deflate=True,
            clean=True,
            deflate_fonts=True,
            deflate_images=True,
            linear=True,
        )
    progress(95, "Menfinalisasi")
    return target
