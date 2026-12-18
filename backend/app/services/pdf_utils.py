from __future__ import annotations

import re
import zipfile
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader, PdfWriter

from app import config
from app.services.base import pdf_document
from app.utils.errors import ToolError


def clean_stem(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"[^A-Za-z0-9._\- ()]+", "_", stem).strip(" .") or "document"
    return stem[:80]


def unique_name(used: set[str], base: str, ext: str) -> str:
    candidate = f"{base}.{ext}"
    index = 2
    while candidate.lower() in used:
        candidate = f"{base}_{index}.{ext}"
        index += 1
    used.add(candidate.lower())
    return candidate


def make_zip(files: Iterable[tuple[str, Path]], output_dir: Path, name: str) -> Path:
    target = output_dir / f"{clean_stem(name)}_pdfstudio.zip"
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for arcname, path in files:
            archive.write(path, arcname=arcname)
    return target


def check_pages(inputs: list[Path]) -> int:
    total = 0
    for path in inputs:
        with pdf_document(path) as doc:
            total += doc.page_count
        if total > config.MAX_PAGES:
            raise ToolError(
                f"Dokumen melebihi batas {config.MAX_PAGES} halaman.", "too_many_pages"
            )
    return total


def merge_pdfs(inputs: list[Path], target: Path, page_sets: list[list[int]] | None = None) -> None:
    writer = PdfWriter()
    for index, path in enumerate(inputs):
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            raise ToolError(
                f"{path.name} dilindungi password.", "password_required"
            )
        indexes = page_sets[index] if page_sets else None
        if indexes is None:
            writer.append(reader)
        else:
            for page_index in indexes:
                if page_index >= len(reader.pages):
                    raise ToolError(
                        f"Halaman {page_index + 1} tidak tersedia di {path.name}.",
                        "invalid_pages",
                    )
                writer.add_page(reader.pages[page_index])
    with target.open("wb") as handle:
        writer.write(handle)


def split_ranges(inputs: list[Path], ranges: list[tuple[int, int]], output_dir: Path) -> list[tuple[str, Path]]:
    if not ranges:
        raise ToolError("Rentang halaman tidak boleh kosong.", "invalid_pages")
    results = []
    for path in inputs:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            raise ToolError(f"{path.name} dilindungi password.", "password_required")
        stem = clean_stem(path.name)
        for start, end in ranges:
            if start < 1 or end < start or end > len(reader.pages):
                raise ToolError(
                    f"Rentang {start}-{end} tidak tersedia di {path.name}.", "invalid_pages"
                )
            writer = PdfWriter()
            for page_index in range(start - 1, end):
                writer.add_page(reader.pages[page_index])
            target = output_dir / f"temp_{len(results):03d}.pdf"
            with target.open("wb") as handle:
                writer.write(handle)
            results.append((f"{stem}_pages_{start}-{end}.pdf", target))
    return results
