from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter

from app.services.base import Progress, no_progress
from app.utils.errors import ToolError


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    source = inputs[0]
    target = output_dir / "repaired.pdf"
    progress(20, "Memindai struktur PDF")
    try:
        reader = PdfReader(str(source), strict=False)
        if reader.is_encrypted:
            raise ToolError("PDF dilindungi password.", "password_required")
        writer = PdfWriter()
        writer.append(reader)
        with target.open("wb") as handle:
            writer.write(handle)
        progress(95, "Menfinalisasi")
        return target
    except ToolError:
        raise
    except Exception:
        pass

    progress(50, "Mencoba pemulihan alternatif")
    try:
        import fitz

        with fitz.open(str(source)) as doc:
            if doc.page_count == 0:
                raise ToolError("PDF tidak dapat dipulihkan.", "repair_failed")
            doc.save(target, garbage=4, deflate=True, clean=True)
        progress(95, "Menfinalisasi")
        return target
    except ToolError:
        raise
    except Exception as exc:
        raise ToolError(
            "PDF terlalu rusak untuk dipulihkan otomatis.", "repair_failed"
        ) from exc
