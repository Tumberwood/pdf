from __future__ import annotations

from dataclasses import dataclass

from app.utils.errors import ToolError


@dataclass(frozen=True)
class ToolSpec:
    name: str
    handler: str
    extensions: frozenset[str]
    min_files: int = 1
    max_files: int = 20
    multiple: bool = True


PDF = frozenset({"pdf"})
IMAGES = frozenset({"jpg", "jpeg", "png", "webp", "bmp", "tif", "tiff"})
WORDS = frozenset({"doc", "docx"})
EXCELS = frozenset({"xls", "xlsx"})
SLIDES = frozenset({"ppt", "pptx"})

SPECS: dict[str, ToolSpec] = {
    # Organize
    "merge": ToolSpec("Gabungkan PDF", "merge", PDF),
    "split": ToolSpec("Pisahkan PDF", "split", PDF, max_files=1),
    "organize": ToolSpec("Atur Halaman", "organize", PDF, max_files=1),
    "rotate": ToolSpec("Putar PDF", "rotate", PDF, max_files=1),
    "remove": ToolSpec("Hapus Halaman", "remove", PDF, max_files=1),
    "extract": ToolSpec("Ekstrak Halaman", "extract", PDF, max_files=1),
    # Optimize
    "compress": ToolSpec("Kompres PDF", "compress", PDF, max_files=1),
    "repair": ToolSpec("Perbaiki PDF", "repair", PDF, max_files=1),
    "optimize": ToolSpec("Optimalkan PDF", "optimize", PDF, max_files=1),
    # Convert
    "pdf-to-word": ToolSpec("PDF ke Word", "pdf_to_word", PDF, max_files=1),
    "word-to-pdf": ToolSpec("Word ke PDF", "word_to_pdf", WORDS),
    "pdf-to-excel": ToolSpec("PDF ke Excel", "pdf_to_excel", PDF, max_files=1),
    "excel-to-pdf": ToolSpec("Excel ke PDF", "excel_to_pdf", EXCELS),
    "pdf-to-powerpoint": ToolSpec("PDF ke PowerPoint", "pdf_to_powerpoint", PDF, max_files=1),
    "powerpoint-to-pdf": ToolSpec("PowerPoint ke PDF", "powerpoint_to_pdf", SLIDES),
    "jpg-to-pdf": ToolSpec("JPG ke PDF", "jpg_to_pdf", IMAGES),
    "pdf-to-jpg": ToolSpec("PDF ke JPG", "pdf_to_jpg", PDF, max_files=1),
    "html-to-pdf": ToolSpec("HTML ke PDF", "html_to_pdf", frozenset({"html", "htm", "txt"})),
    # Edit
    "page-numbers": ToolSpec("Nomor Halaman", "page_numbers", PDF, max_files=1),
    "watermark": ToolSpec("Tanda Air", "watermark", PDF, max_files=1),
    "protect": ToolSpec("Lindungi PDF", "protect", PDF, max_files=1),
    "unlock": ToolSpec("Buka Kunci PDF", "unlock", PDF, max_files=1),
    "sign": ToolSpec("Tanda Tangan", "sign", PDF, max_files=1),
    "crop": ToolSpec("Potong PDF", "crop", PDF, max_files=1),
    "metadata": ToolSpec("Edit Metadata", "metadata", PDF, max_files=1),
    # Advanced
    "ocr": ToolSpec("OCR PDF", "ocr", PDF, max_files=1),
    "extract-text": ToolSpec("Ekstrak Teks", "extract_text", PDF, max_files=1),
    "compare": ToolSpec("Bandingkan PDF", "compare", PDF, min_files=2, max_files=2),
    "scan-to-pdf": ToolSpec("Scan ke PDF", "scan_to_pdf", IMAGES),
}


def get_spec(tool: str) -> ToolSpec:
    spec = SPECS.get(tool)
    if not spec:
        raise ToolError("Tool tidak ditemukan.", "unknown_tool")
    return spec
