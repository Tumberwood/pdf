from __future__ import annotations

import os
from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

DPI = 300


def tesseract_ready() -> bool:
    configured = os.getenv("PDFSTUDIO_TESSERACT")
    if configured:
        import pytesseract

        pytesseract.pytesseract.tesseract_cmd = configured
    try:
        import pytesseract

        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    if not tesseract_ready():
        raise ToolError(
            "Mesin OCR (Tesseract) belum terpasang di server. Hubungi administrator untuk mengaktifkan fitur ini.",
            "ocr_unavailable",
        )
    import pytesseract

    language = str(options.get("language", "eng"))[:40]
    source = inputs[0]
    target = output_dir / "ocr.pdf"
    scale = DPI / 72

    with pdf_document(source) as doc:
        total = doc.page_count
        if total > 50:
            raise ToolError("OCR dibatasi maksimal 50 halaman per proses.", "too_many_pages")
        for index, page in enumerate(doc):
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY, alpha=False)
            try:
                data = pytesseract.image_to_data(
                    pix.tobytes("png"),
                    lang=language,
                    config="--oem 3 --psm 6",
                    output_type=pytesseract.Output.DICT,
                )
            except Exception as exc:
                raise ToolError(
                    "OCR gagal. Periksa bahasa yang dipilih dan pemasangan Tesseract.",
                    "ocr_failed",
                ) from exc
            for i, text in enumerate(data.get("text", [])):
                text = str(text).strip()
                confidence = int(data.get("conf", ["-1"])[i] or -1)
                if not text or confidence < 10:
                    continue
                x = float(data["left"][i]) / scale
                y = (float(data["top"][i]) + float(data["height"][i]) * 0.8) / scale
                size = max(5, min(30, float(data["height"][i]) / scale * 0.8))
                try:
                    page.insert_text((x, y), text, fontname="helv", fontsize=size, render_mode=3)
                except Exception:
                    continue
            progress(15 + int(80 * (index + 1) / total), "Mengenali teks")
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
