from __future__ import annotations

import io
import shutil
from pathlib import Path

import fitz
from PIL import Image

from app.services.base import Progress, no_progress, pdf_document
from app.utils.errors import ToolError

# (target_dpi_for_downscale, jpeg_quality, mode)
# 80 = optimasi ringan/lossless-first (tanpa recompress gambar)
# 60 = recompress gambar besar secara terkontrol
# 40 = recompress lebih agresif
LEVELS = {
    "80": (180, 85, "light"),
    "60": (120, 72, "balanced"),
    "40": (96, 55, "max"),
    # Alias lama
    "high": (180, 85, "light"),
    "medium": (120, 72, "balanced"),
    "low": (96, 55, "max"),
}


def _jpeg_bytes(pix: fitz.Pixmap, quality: int) -> bytes:
    # Gunakan Pillow agar konversi warna lebih aman (CMYK->RGB) dan JPEG konsisten.
    mode = "RGBA" if pix.alpha else "RGB"
    img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
    if img.mode == "RGBA":
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[-1])
        img = bg
    elif img.mode != "RGB":
        img = img.convert("RGB")
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=quality, optimize=True, subsampling="4:2:0")
    return out.getvalue()


def run(inputs: list[Path], options: dict, output_dir: Path, progress: Progress = no_progress) -> Path:
    level = str(options.get("level", "60")).lower()
    if level not in LEVELS:
        raise ToolError("Level kompresi tidak valid.", "invalid_option")
    target_dpi, quality, mode = LEVELS[level]
    source = inputs[0]
    target = output_dir / "compressed.pdf"

    with pdf_document(source) as doc:
        total = doc.page_count
        replaced: set[int] = set()

        # 80/light: jangan recompress gambar (hindari perubahan warna/artefak). Hanya optimasi struktur.
        if mode != "light":
            for index, page in enumerate(doc):
                for image in page.get_images(full=True):
                    xref = image[0]
                    if xref in replaced:
                        continue
                    replaced.add(xref)
                    try:
                        pix = fitz.Pixmap(doc, xref)
                        # Lewati gambar dengan alpha/SMask/warna khusus agar transparansi & warna aman.
                        if pix.alpha:
                            pix = None
                            continue
                        # Lewati CMYK/warna non-RGB agar tidak ada pergeseran warna (mis. logo jadi kehijauan).
                        if pix.colorspace is None or pix.colorspace.n != 3:
                            pix = None
                            continue
                        if pix.width < 32 or pix.height < 32:
                            continue

                        # Downscale hanya jika gambar jauh lebih besar dari kebutuhan target.
                        max_dim = 2200 if mode == "balanced" else 1600
                        scale = 1.0
                        if max(pix.width, pix.height) > max_dim:
                            scale = min(scale, max_dim / float(max(pix.width, pix.height)))
                        # Perkiraan DPI kasar: jika sangat besar, kecilkan sedikit sesuai level.
                        if scale >= 0.98 and mode == "max" and max(pix.width, pix.height) > 1400:
                            scale = 0.85
                        if scale < 0.98:
                            new_pix = fitz.Pixmap(pix, fitz.Matrix(scale, scale), None)
                            pix = new_pix

                        new_bytes = _jpeg_bytes(pix, quality)
                        # Hanya ganti jika benar-benar lebih kecil.
                        old_size = len(doc.xref_stream(xref) or b"")
                        if not old_size or len(new_bytes) < old_size * 0.95:
                            page.replace_image(xref, stream=new_bytes)
                    except Exception:
                        continue
                if (index + 1) % 10 == 0 or index + 1 == total:
                    progress(15 + int(75 * (index + 1) / total), "Mengompres halaman")

        progress(90, "Menyimpan hasil")
        save_kwargs = dict(garbage=4, deflate=True, clean=True, deflate_images=True, deflate_fonts=True)
        # linearize bisa membantu, tapi aman dicoba; fallback jika gagal.
        try:
            doc.save(target, linear=True, **save_kwargs)
        except Exception:
            doc.save(target, **save_kwargs)

    progress(95, "Menfinalisasi")

    # Jika hasil tidak lebih kecil, tetap kembalikan hasil optimasi (bukan selalu copy asli)
    # agar perilaku konsisten; tapi untuk mode light jangan membesar jauh tanpa alasan.
    if target.stat().st_size >= source.stat().st_size and mode == "light":
        shutil.copyfile(source, target)
    return target
