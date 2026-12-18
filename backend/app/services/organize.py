from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    raw = str(options.get("order", "")).strip()
    if not raw:
        raise ToolError("Masukkan urutan halaman, misalnya 3,1,2.", "invalid_pages")

    with pdf_document(source) as doc:
        total = doc.page_count
        try:
            order = [int(part.strip()) - 1 for part in raw.replace(";", ",").split(",") if part.strip()]
        except ValueError as exc:
            raise ToolError("Urutan halaman tidak valid.", "invalid_pages") from exc
        if len(order) != total or sorted(order) != list(range(total)):
            raise ToolError(
                f"Urutan harus memuat setiap halaman 1 sampai {total} tepat satu kali.",
                "invalid_pages",
            )
        result = fitz_open()
        try:
            for index, page_index in enumerate(order):
                result.insert_pdf(doc, from_page=page_index, to_page=page_index)
                if (index + 1) % 10 == 0:
                    progress(20 + int(70 * (index + 1) / total), "Menyusun halaman")
            target = output_dir / "organized.pdf"
            result.save(target, garbage=3, deflate=True)
        finally:
            result.close()
    progress(95, "Menfinalisasi")
    return target


def fitz_open():
    import fitz

    return fitz.open()
