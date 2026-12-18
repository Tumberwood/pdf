from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter

from app.services.base import Progress, no_progress
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    password = str(options.get("password", ""))
    if not password:
        raise ToolError("Masukkan password PDF.", "missing_password")
    reader = PdfReader(str(inputs[0]), strict=False)
    if not reader.is_encrypted:
        raise ToolError("PDF tidak dilindungi password.", "not_encrypted")
    try:
        result = reader.decrypt(password)
    except Exception as exc:
        raise ToolError("Password tidak valid.", "invalid_password") from exc
    if not result:
        raise ToolError("Password salah.", "invalid_password")
    progress(40, "Membuka dokumen")
    writer = PdfWriter()
    writer.append(reader)
    target = output_dir / "unlocked.pdf"
    with target.open("wb") as handle:
        writer.write(handle)
    progress(95, "Menfinalisasi")
    return target
