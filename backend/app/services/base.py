from __future__ import annotations

from pathlib import Path
from typing import Callable

from app.utils.errors import ToolError

Progress = Callable[[int, str], None]


def no_progress(value: int, message: str) -> None:
    return None


def ensure_pdf(path: Path) -> None:
    if path.suffix.lower() != ".pdf":
        raise ToolError(f"{path.name} bukan file PDF.", "unsupported_format")


def pdf_document(path: Path):
    import fitz

    try:
        doc = fitz.open(path)
    except Exception as exc:  # pragma: no cover - depends on corrupt sample
        raise ToolError(f"Gagal membaca PDF {path.name}: {exc}", "invalid_pdf") from exc
    if doc.needs_pass:
        raise ToolError(
            f"{path.name} dilindungi password. Gunakan tool Unlock PDF terlebih dahulu.",
            "password_required",
        )
    if doc.page_count == 0:
        doc.close()
        raise ToolError(f"{path.name} tidak memiliki halaman.", "empty_pdf")
    return doc


def count_pdfs(paths: list[Path], limit: int) -> int:
    total = 0
    for path in paths:
        doc = pdf_document(path)
        total += doc.page_count
        doc.close()
        if total > limit:
            raise ToolError(
                f"Dokumen melebihi batas {limit} halaman.", "too_many_pages"
            )
    return total
