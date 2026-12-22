from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError
from app.utils.validation import parse_pages


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    raw_pages = options.get("pages")
    if raw_pages is None or not str(raw_pages).strip():
        raise ToolError("Pilih minimal satu halaman untuk dipertahankan.", "invalid_pages")
    with pdf_document(source) as doc:
        total = doc.page_count
        keep = set(parse_pages(raw_pages, total))
        if not keep:
            raise ToolError("Pilih minimal satu halaman untuk dipertahankan.", "invalid_pages")
        if len(keep) == total:
            # Semua halaman dipertahankan: salin dokumen apa adanya.
            target = output_dir / "removed.pdf"
            doc.save(target, garbage=3, deflate=True)
        else:
            remove_indexes = [i for i in range(total) if i not in keep]
            for index in reversed(remove_indexes):
                doc.delete_page(index)
            target = output_dir / "removed.pdf"
            doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
