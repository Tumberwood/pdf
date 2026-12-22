from __future__ import annotations

import base64
import binascii
import io
from pathlib import Path

import fitz
from PIL import Image

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError
from app.utils.validation import parse_pages

POSITIONS = {"center", "top-left", "top-right", "bottom-left", "bottom-right"}


def _parse_color(value: str) -> tuple[float, float, float]:
    value = str(value or "#7A7F99").strip()
    if value.startswith("#"):
        value = value[1:]
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    if len(value) != 6:
        return (0.48, 0.5, 0.6)
    try:
        r = int(value[0:2], 16) / 255
        g = int(value[2:4], 16) / 255
        b = int(value[4:6], 16) / 255
        return (r, g, b)
    except ValueError:
        return (0.48, 0.5, 0.6)


def _decode_image(data: str) -> bytes | None:
    if not data:
        return None
    try:
        if "," in data:
            data = data.split(",", 1)[1]
        return base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ToolError("Gambar watermark tidak valid.", "invalid_image") from exc


def _place_rect(page_rect: fitz.Rect, width: float, height: float, position: str) -> fitz.Rect:
    margin = 24
    cx = page_rect.width / 2
    cy = page_rect.height / 2
    if position == "top-left":
        x0, y0 = margin, margin
    elif position == "top-right":
        x0, y0 = page_rect.width - width - margin, margin
    elif position == "bottom-left":
        x0, y0 = margin, page_rect.height - height - margin
    elif position == "bottom-right":
        x0, y0 = page_rect.width - width - margin, page_rect.height - height - margin
    else:
        x0, y0 = cx - width / 2, cy - height / 2
    return fitz.Rect(x0, y0, x0 + width, y0 + height)


def _prepare_image(image_bytes: bytes, box_w: float, box_h: float, opacity: float, angle: int) -> bytes:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    # scale to fit box
    ratio = min(box_w / img.width, box_h / img.height, 1.0)
    new_size = (max(1, int(img.width * ratio)), max(1, int(img.height * ratio)))
    img = img.resize(new_size, Image.Resampling.LANCZOS)

    # apply opacity while preserving transparency
    if opacity < 1:
        alpha = img.getchannel("A")
        alpha = alpha.point(lambda a: int(a * opacity))
        img.putalpha(alpha)

    if angle:
        img = img.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)

    out = io.BytesIO()
    img.save(out, format="PNG")
    return out.getvalue()


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    mode = str(options.get("mode", "text")).lower()
    if mode not in {"text", "image"}:
        raise ToolError("Jenis watermark tidak valid.", "invalid_option")
    try:
        opacity = float(options.get("opacity", 0.2))
        angle = int(options.get("angle", 45))
    except (TypeError, ValueError) as exc:
        raise ToolError("Pengaturan watermark tidak valid.", "invalid_option") from exc
    if not 0.02 <= opacity <= 1:
        raise ToolError("Opasitas harus antara 0,02 dan 1.", "invalid_option")
    if angle not in (0, 45, 90, 135, 180, 270):
        raise ToolError("Sudut watermark tidak valid.", "invalid_option")
    position = str(options.get("position", "center")).lower()
    if position not in POSITIONS:
        raise ToolError("Posisi watermark tidak valid.", "invalid_option")

    text = str(options.get("text", "")).strip()[:120]
    image_bytes = _decode_image(str(options.get("imageData", "")))
    if mode == "text" and not text:
        raise ToolError("Masukkan teks watermark.", "missing_text")
    if mode == "image" and not image_bytes:
        raise ToolError("Unggah gambar watermark.", "missing_image")

    font_size = int(options.get("fontSize", 48) or 48)
    font_size = max(8, min(200, font_size))
    image_scale = float(options.get("imageScale", 35) or 35)
    image_scale = max(5, min(100, image_scale))
    color = _parse_color(str(options.get("color", "#7A7F99")))

    with pdf_document(inputs[0]) as doc:
        total = doc.page_count
        selected = set(parse_pages(options.get("pages"), total)) if str(options.get("pages", "")).strip() else set(range(total))
        for index, page in enumerate(doc):
            if index not in selected:
                continue
            rect = page.rect
            if mode == "text":
                width = fitz.get_text_length(text, fontname="helv", fontsize=font_size)
                height = font_size * 1.2
                box = _place_rect(rect, width, height, position)
                point = fitz.Point(box.x0, box.y0 + font_size)
                morph = (fitz.Point(box.x0 + width / 2, box.y0 + height / 2), fitz.Matrix(angle)) if angle else None
                page.insert_text(
                    point,
                    text,
                    fontname="helv",
                    fontsize=font_size,
                    color=color,
                    fill_opacity=opacity,
                    morph=morph,
                    overlay=True,
                )
            else:
                # Compute target box (before rotation) then prepare rotated PNG.
                base_w = rect.width * (image_scale / 100.0)
                base_h = rect.height * (image_scale / 100.0)
                prepared = _prepare_image(image_bytes, base_w, base_h, opacity, angle)
                pix = fitz.Pixmap(prepared)
                box = _place_rect(rect, pix.width, pix.height, position)
                page.insert_image(box, stream=prepared, keep_proportion=True, overlay=True)
            if (index + 1) % 10 == 0 or index + 1 == total:
                progress(20 + int(70 * (index + 1) / total), "Menambahkan watermark")
        target = output_dir / "watermarked.pdf"
        doc.save(target, garbage=3, deflate=True)
    progress(95, "Menfinalisasi")
    return target
