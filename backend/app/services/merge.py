from __future__ import annotations

import json
import re
from pathlib import Path

from app.services.base import Progress, no_progress
from app.services.pdf_utils import check_pages, clean_stem, merge_pdfs
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    if len(inputs) < 2:
        raise ToolError("Gabungkan PDF membutuhkan minimal dua file.", "not_enough_files")
    check_pages(inputs)
    progress(25, "Menggabungkan dokumen")

    page_sets = None
    if options.get("selection"):
        try:
            raw = json.loads(options["selection"])
        except (TypeError, ValueError) as exc:
            raise ToolError("Pilihan halaman tidak valid.", "invalid_pages") from exc
        if not isinstance(raw, dict) or len(raw) != len(inputs):
            raise ToolError("Pilihan halaman tidak lengkap.", "invalid_pages")
        page_sets = []
        for path in inputs:
            original = re.sub(r"^\d+_", "", path.name)
            value = raw.get(original, raw.get(path.name))
            if not isinstance(value, list) or not value:
                raise ToolError(f"Pilihan halaman untuk {original} kosong.", "invalid_pages")
            page_sets.append([int(item) for item in value])

    target = output_dir / "merged.pdf"
    merge_pdfs(inputs, target, page_sets)
    progress(95, "Menfinalisasi")
    return target
