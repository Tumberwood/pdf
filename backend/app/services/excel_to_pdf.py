from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from app.services.base import Progress, no_progress
from app.services.pdf_utils import clean_stem, make_zip
from app.utils.docgen import create_table_pdf
from app.utils.errors import ToolError


def workbook_rows(path: Path) -> list[list[object]]:
    if path.suffix.lower() == ".xls":
        import xlrd

        book = xlrd.open_workbook(str(path))
        rows: list[list[object]] = []
        for sheet in book.sheets():
            rows.append([f"[Sheet: {sheet.name}]"])
            for index in range(sheet.nrows):
                rows.append([sheet.cell_value(index, col) for col in range(sheet.ncols)])
        return rows

    book = load_workbook(str(path), read_only=True, data_only=True)
    rows: list[list[object]] = []
    try:
        for sheet in book.worksheets:
            rows.append([f"[Sheet: {sheet.title}]"])
            for values in sheet.iter_rows(values_only=True):
                if any(value is not None for value in values):
                    rows.append(list(values))
    finally:
        book.close()
    return rows


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    results: list[tuple[str, Path]] = []
    for index, path in enumerate(inputs):
        progress(10 + int(70 * index / len(inputs)), "Mengonversi spreadsheet")
        target = output_dir / f"temp_{index:03d}.pdf"
        rows = workbook_rows(path)
        create_table_pdf(rows, target, title=clean_stem(path.name))
        results.append((f"{clean_stem(path.name)}.pdf", target))
    progress(90, "Membuat hasil")
    if len(results) == 1:
        final = output_dir / results[0][0]
        results[0][1].replace(final)
        return final
    return make_zip(results, output_dir, "excel_to_pdf")
