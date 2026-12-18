from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter

from app.services.base import Progress, no_progress
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    password = str(options.get("password", ""))
    if len(password) < 4 or len(password) > 128:
        raise ToolError("Password harus 4 sampai 128 karakter.", "invalid_password")
    owner = str(options.get("ownerPassword", "")) or password
    reader = PdfReader(str(inputs[0]), strict=False)
    if reader.is_encrypted:
        raise ToolError("PDF sudah dilindungi. Buka kunci terlebih dahulu.", "already_encrypted")
    progress(30, "Menyalin dokumen")
    writer = PdfWriter()
    writer.append(reader)
    progress(60, "Mengenkripsi dokumen")
    writer.encrypt(user_password=password, owner_password=owner, algorithm="AES-256")
    target = output_dir / "protected.pdf"
    with target.open("wb") as handle:
        writer.write(handle)
    progress(95, "Menfinalisasi")
    return target
