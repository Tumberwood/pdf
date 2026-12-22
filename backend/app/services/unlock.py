from __future__ import annotations

import shutil
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from app.services.base import Progress, no_progress
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    password = str(options.get("password", "") or "")
    reader = PdfReader(str(source), strict=False)
    target = output_dir / "unlocked.pdf"

    if not reader.is_encrypted:
        # Tidak ada enkripsi; tidak perlu password.
        shutil.copyfile(source, target)
        progress(95, "Menfinalisasi")
        return target

    # Beberapa PDF hanya punya pembatasan owner (user password kosong).
    decrypted = False
    try:
        if reader.decrypt(""):  # coba password kosong dulu
            decrypted = True
    except Exception:
        decrypted = False

    if not decrypted:
        if not password:
            raise ToolError("PDF ini dilindungi password. Masukkan password untuk membukanya.", "missing_password")
        try:
            result = reader.decrypt(password)
        except Exception as exc:
            raise ToolError("Password tidak valid.", "invalid_password") from exc
        if not result:
            raise ToolError("Password salah.", "invalid_password")

    progress(40, "Membuka dokumen")
    writer = PdfWriter()
    writer.append(reader)
    # Pastikan tidak ada enkripsi tersisa.
    try:
        writer.encrypt(user_password="", owner_password="")
        # pypdf menulis enkripsi jika dipanggil; untuk benar-benar tanpa proteksi kita tulis tanpa encrypt.
        # Jadi buat writer baru tanpa encrypt.
    except Exception:
        pass
    writer2 = PdfWriter()
    writer2.append(reader)
    with target.open("wb") as handle:
        writer2.write(handle)
    progress(95, "Menfinalisasi")
    return target
