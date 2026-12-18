from __future__ import annotations

import base64
import binascii
from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

POSITIONS = {"bottom-right": "br", "bottom-left": "bl", "top-right": "tr", "top-left": "tl"}


def decode_image(data: str) -> bytes | None:
    if not data:
        return None
    try:
        if "," in data:
            data = data.split(",", 1)[1]
        return base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ToolError("Gambar tanda tangan tidak valid.", "invalid_image") from exc


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    text = str(options.get("text", "")).strip()[:80]
    image = decode_image(str(options.get("imageData", "")))
    if not text and not image:
        raise ToolError("Masukkan teks tanda tangan atau unggah gambar.", "missing_signature")
    position = str(options.get("position", "bottom-right"))
    if position not in POSITIONS:
        raise ToolError("Posisi tanda tangan tidak valid.", "invalid_option")
    try:
        font_size = int(options.get("fontSize", 20))
    except (TypeError, ValueError) as exc:
        raise ToolError("Ukuran font tidak valid.", "invalid_option") from exc
    if font_size < 8 or font_size > 72:
        raise ToolError("Ukuran font di luar rentang.", "invalid_option")

    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        for index, page in enumerate(doc):
            rect = page.rect
            x = rect.width - 200 if position.endswith("right") else 30
            y = rect.height - 70 if position.startswith("bottom") else 70
            if image:
                target_rect = fitz.Rect(x, y - font_size, x + 160, y + 10)
                page.insert_image(target_rect, stream=image, keep_proportion=True, overlay=True)
            if text:
                page.insert_text(
                    (x, y),
                    text,
                    fontname="helv",
                    fontsize=font_size,
                    color=(0.1, 0.2, 0.55),
                    overlay=True,
                )
            if (index + 1) % 10 == 0:
                progress(20 + int(70 * (index + 1) / total), "Menandatangani halaman")
        target = output_dir / "signed.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
