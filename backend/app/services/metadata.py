from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document

FIELDS = ("title", "author", "subject", "keywords", "creator")


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    with pdf_document(inputs[0]) as doc:
        metadata = doc.metadata or {}
        for key in FIELDS:
            if key in options:
                metadata[key] = str(options[key] or "")[:500]
        metadata["producer"] = "PDF Studio"
        doc.set_metadata(metadata)
        target = output_dir / "metadata.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
