from __future__ import annotations

import html as html_module
from pathlib import Path

from app.services.base import Progress, no_progress
from app.utils.docgen import create_pdf
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    target = output_dir / "converted.pdf"
    raw = source.read_bytes()
    if len(raw) > 20 * 1024 * 1024:
        raise ToolError("File HTML terlalu besar.", "file_too_large")
    text = raw.decode("utf-8", errors="replace")
    progress(25, "Membaca dokumen")

    if source.suffix.lower() in {".html", ".htm"}:
        try:
            from xhtml2pdf import pisa

            with target.open("wb") as handle:
                result = pisa.CreatePDF(text, dest=handle, encoding="utf-8")
            if target.stat().st_size > 0 and not result.err:
                progress(95, "Menfinalisasi")
                return target
        except Exception:
            pass

    progress(55, "Mengonversi sebagai teks")
    lines = []
    for line in html_module.unescape(text).splitlines():
        cleaned = line.strip()
        if cleaned and not cleaned.startswith(("<", ">", "{", "}", "@import", "script", "style")):
            lines.append(cleaned[:300])
    return create_pdf(lines[:2000], target, title=source.stem)
