from __future__ import annotations

import base64
import binascii
import json
from pathlib import Path

import fitz

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

POSITIONS = {"bottom-right", "bottom-left", "top-right", "top-left"}


def decode_image(data: str) -> bytes | None:
    if not data:
        return None
    try:
        if "," in data:
            data = data.split(",", 1)[1]
        return base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ToolError("Gambar tanda tangan tidak valid.", "invalid_image") from exc


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _parse_color(value: object, default: tuple[float, float, float] = (0.1, 0.2, 0.55)) -> tuple[float, float, float]:
    if not isinstance(value, str):
        return default
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)
    if len(v) != 6:
        return default
    try:
        r = int(v[0:2], 16) / 255.0
        g = int(v[2:4], 16) / 255.0
        b = int(v[4:6], 16) / 255.0
    except ValueError:
        return default
    return (r, g, b)


def _placement_rect(page_rect: fitz.Rect, placement: dict) -> fitz.Rect:
    # placement values are ratios (0..1) relative to page size, y from top.
    try:
        x = float(placement.get("x", 0.65))
        y = float(placement.get("y", 0.82))
        w = float(placement.get("w", 0.25))
        h = float(placement.get("h", 0.08))
    except (TypeError, ValueError):
        x, y, w, h = 0.65, 0.82, 0.25, 0.08
    w = _clamp(w, 0.03, 1.0)
    h = _clamp(h, 0.02, 1.0)
    x = _clamp(x, 0.0, 1.0 - w)
    y = _clamp(y, 0.0, 1.0 - h)
    x0 = page_rect.x0 + x * page_rect.width
    y0 = page_rect.y0 + y * page_rect.height
    return fitz.Rect(x0, y0, x0 + w * page_rect.width, y0 + h * page_rect.height)


def _legacy_rect(page_rect: fitz.Rect, position: str, font_size: int) -> fitz.Rect:
    x = page_rect.width - 200 if position.endswith("right") else 30
    y = page_rect.height - 70 if position.startswith("bottom") else 70
    return fitz.Rect(x, y - font_size, x + 160, y + 10)


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    text = str(options.get("text", "")).strip()[:80]
    image = decode_image(str(options.get("imageData", "")))
    if not text and not image:
        raise ToolError("Masukkan teks tanda tangan atau unggah gambar.", "missing_signature")
    position = str(options.get("position", "bottom-right"))
    if position not in POSITIONS:
        position = "bottom-right"
    try:
        font_size = int(options.get("fontSize", 20))
    except (TypeError, ValueError) as exc:
        raise ToolError("Ukuran font tidak valid.", "invalid_option") from exc
    if font_size < 8 or font_size > 72:
        raise ToolError("Ukuran font di luar rentang.", "invalid_option")
    color = _parse_color(options.get("color"), (0.1, 0.2, 0.55))

    placement = None
    raw_placement = options.get("placement")
    if raw_placement:
        try:
            placement = json.loads(raw_placement) if isinstance(raw_placement, str) else raw_placement
        except Exception:
            placement = None
        if not isinstance(placement, dict):
            placement = None

    target_page = None
    if placement:
        try:
            target_page = int(placement.get("page", 1))
        except (TypeError, ValueError):
            target_page = 1

    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        pages = range(total) if not placement else [max(0, min(total - 1, (target_page or 1) - 1))]
        for index in pages:
            page = doc[index]
            rect = page.rect
            box = _placement_rect(rect, placement) if placement else _legacy_rect(rect, position, font_size)

            if image:
                page.insert_image(box, stream=image, keep_proportion=True, overlay=True)
            elif text:
                # scale font to box height for visibility
                effective_font = max(8, min(72, int(box.height * 0.6))) if placement else font_size
                text_y = box.y0 + effective_font
                # keep within box/page
                if text_y > box.y1:
                    text_y = box.y1 - 2
                text_y = min(text_y, rect.y1 - 2)
                text_x = box.x0 + 2
                page.insert_text(
                    (text_x, text_y),
                    text,
                    fontname="helv",
                    fontsize=effective_font,
                    color=color,
                    overlay=True,
                )
            progress(85, "Menandatangani halaman")
        target = output_dir / "signed.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
