from __future__ import annotations

import difflib
from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.utils.docgen import create_pdf
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    if len(inputs) != 2:
        raise ToolError("Bandingkan PDF membutuhkan dua file.", "not_enough_files")
    texts: list[list[str]] = []
    for path in inputs:
        with pdf_document(path) as doc:
            if doc.page_count > 100:
                raise ToolError("Perbandingan dibatasi maksimal 100 halaman per dokumen.", "too_many_pages")
            texts.append([page.get_text("text").splitlines() for page in doc])
    progress(30, "Membandingkan isi")

    lines = [
        "LAPORAN PERBANDINGAN PDF",
        f"Dokumen A: {inputs[0].name}",
        f"Dokumen B: {inputs[1].name}",
        f"Jumlah halaman: {len(texts[0])} vs {len(texts[1])}",
        "",
    ]
    differences = 0
    total_pages = max(len(texts[0]), len(texts[1]))
    for index in range(total_pages):
        left = texts[0][index] if index < len(texts[0]) else []
        right = texts[1][index] if index < len(texts[1]) else []
        lines.append(f"===== Halaman {index + 1} =====")
        if left == right:
            lines.append("Identik")
        else:
            differences += 1
            for line in difflib.unified_diff(left, right, fromfile="Dokumen A", tofile="Dokumen B", lineterm="", n=1):
                lines.append(line[:180])
            lines.append("")
        if (index + 1) % 10 == 0:
            progress(30 + int(55 * (index + 1) / total_pages), "Membandingkan halaman")

    lines.append(f"Total halaman berbeda: {differences}")
    target = output_dir / "comparison.pdf"
    create_pdf(lines[:5000], target, title="Perbandingan PDF")
    progress(95, "Menfinalisasi")
    return target
