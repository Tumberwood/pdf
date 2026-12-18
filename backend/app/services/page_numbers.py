from __future__ import annotations

from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

POSITIONS = {"bottom-center": "bc", "bottom-right": "br", "bottom-left": "bl", "top-center": "tc", "top-right": "tr", "top-left": "tl"}


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    position = str(options.get("position", "bottom-center"))
    if position not in POSITIONS:
        raise ToolError("Posisi nomor tidak valid.", "invalid_option")
    try:
        start = int(options.get("start", 1))
        font_size = int(options.get("fontSize", 11))
    except (TypeError, ValueError) as exc:
        raise ToolError("Nomor awal atau ukuran font tidak valid.", "invalid_option") from exc
    if start < 0 or font_size < 6 or font_size > 72:
        raise ToolError("Nomor awal atau ukuran font di luar rentang.", "invalid_option")
    prefix = str(options.get("prefix", ""))[:12]
    suffix = str(options.get("suffix", ""))[:12]

    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        for index, page in enumerate(doc):
            label = f"{prefix}{start + index}{suffix}"
            width = fitz.get_text_length(label, fontname="helv", fontsize=font_size)
            rect = page.rect
            margin = 28
            if position.startswith("bottom"):
                y = rect.height - margin
            else:
                y = margin
            if position.endswith("center"):
                x = (rect.width - width) / 2
            elif position.endswith("right"):
                x = rect.width - width - margin
            else:
                x = margin
            page.insert_text((x, y), label, fontname="helv", fontsize=font_size, color=(0.15, 0.15, 0.2))
            if (index + 1) % 20 == 0:
                progress(20 + int(70 * (index + 1) / total), "Menambahkan nomor")
        target = output_dir / "numbered.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
