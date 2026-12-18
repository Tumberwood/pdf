from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pdfplumber
from openpyxl import Workbook

from app.services.base import Progress, no_progress
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    target = output_dir / "converted.xlsx"
    workbook = Workbook()
    workbook.remove(workbook.active)
    found_tables = False

    with pdfplumber.open(str(inputs[0])) as pdf:
        if not pdf.pages:
            raise ToolError("PDF tidak memiliki halaman.", "empty_pdf")
        if len(pdf.pages) > 100:
            raise ToolError("PDF ke Excel hanya mendukung maksimal 100 halaman.", "too_many_pages")
        for index, page in enumerate(pdf.pages):
            sheet = workbook.create_sheet(title=f"Halaman {index + 1}"[:31])
            tables = page.extract_tables() or []
            if tables:
                found_tables = True
                for table in tables:
                    for row in table:
                        sheet.append([cell or "" for cell in row])
                    sheet.append([])
            else:
                rows: dict[int, list[str]] = defaultdict(list)
                for word in page.extract_words() or []:
                    key = int(round(word["top"] / 8))
                    rows[key].append(word["text"])
                for key in sorted(rows):
                    sheet.append(rows[key])
            progress(20 + int(70 * (index + 1) / len(pdf.pages)), "Mengekstrak tabel")

    if not found_tables and not workbook.worksheets:
        raise ToolError("Tidak ada data yang dapat diekstrak.", "no_content")
    workbook.save(target)
    progress(95, "Menfinalisasi")
    return target
