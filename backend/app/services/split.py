from __future__ import annotations

from pathlib import Path

from app.services.base import Progress, no_progress, pdf_document
from app.services.pdf_utils import check_pages, clean_stem, make_zip, split_ranges
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    path = inputs[0]
    check_pages(inputs)
    mode = str(options.get("mode", "all")).lower()
    stem = clean_stem(path.name)

    with pdf_document(path) as doc:
        total = doc.page_count

    if mode == "every":
        try:
            size = int(options.get("every", 1))
        except (TypeError, ValueError) as exc:
            raise ToolError("Jumlah halaman per berkas tidak valid.", "invalid_option") from exc
        if size < 1 or size > total:
            raise ToolError("Jumlah halaman per berkas tidak valid.", "invalid_option")
        ranges = [(start, min(start + size - 1, total)) for start in range(1, total + 1, size)]
    elif mode == "ranges":
        raw = str(options.get("ranges", "")).strip()
        if not raw:
            raise ToolError("Masukkan rentang halaman, misalnya 1-3,4-6.", "invalid_pages")
        ranges = []
        for part in raw.replace(";", ",").split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                left, _, right = part.partition("-")
                try:
                    start, end = int(left), int(right)
                except ValueError as exc:
                    raise ToolError(f"Rentang tidak valid: {part}", "invalid_pages") from exc
            else:
                try:
                    start = end = int(part)
                except ValueError as exc:
                    raise ToolError(f"Rentang tidak valid: {part}", "invalid_pages") from exc
            if start < 1 or end < start or end > total:
                raise ToolError(f"Rentang {part} melebihi jumlah halaman ({total}).", "invalid_pages")
            ranges.append((start, end))
        if not ranges:
            raise ToolError("Rentang halaman tidak boleh kosong.", "invalid_pages")
    elif mode == "all":
        ranges = [(page, page) for page in range(1, total + 1)]
    else:
        raise ToolError("Mode pisahkan tidak valid.", "invalid_option")

    progress(30, "Memisahkan halaman")
    files = split_ranges(inputs, ranges, output_dir)
    progress(85, "Membuat arsip")
    if len(files) == 1:
        source = files[0][1]
        target = output_dir / files[0][0]
        if source != target:
            source.replace(target)
        return target
    return make_zip(files, output_dir, f"{stem}_split")
