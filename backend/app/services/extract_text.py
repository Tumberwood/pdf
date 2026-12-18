from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    with_header = str(options.get("header", "true")).lower() in {"true", "1", "yes"}
    target = output_dir / "extracted.txt"
    lines: list[str] = []
    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        for index, page in enumerate(doc):
            text = page.get_text("text").strip()
            if with_header:
                lines.append(f"===== Halaman {index + 1} =====")
            lines.append(text)
            lines.append("")
            if (index + 1) % 10 == 0:
                progress(20 + int(70 * (index + 1) / total), "Mengekstrak teks")
    if not "".join(lines).strip():
        raise ToolError("PDF ini tidak memiliki teks yang dapat diekstrak. Coba OCR PDF.", "no_text")
    target.write_text("\n".join(lines), encoding="utf-8")
    progress(95, "Menfinalisasi")
    return target
