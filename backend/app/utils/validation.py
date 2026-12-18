from __future__ import annotations

import re
from pathlib import Path

from fastapi import UploadFile

from app import config
from app.utils.errors import ToolError

_SAFE_NAME = re.compile(r"[^A-Za-z0-9._\- ()]+")

MAGIC = [
    (b"%PDF-", "pdf"),
    (b"\xff\xd8\xff", "jpg"),
    (b"\x89PNG\r\n\x1a\n", "png"),
    (b"RIFF", "webp"),
    (b"BM", "bmp"),
    (b"II*\x00", "tif"),
    (b"MM\x00*", "tif"),
    (b"PK\x03\x04", "office"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "ole"),
]


def safe_filename(name: str | None) -> str:
    if not name:
        return "document"
    cleaned = Path(name.replace("\\", "/")).name
    cleaned = _SAFE_NAME.sub("_", cleaned).strip(" .") or "document"
    return cleaned[:120]


def sniff_kind(head: bytes) -> str | None:
    for magic, kind in MAGIC:
        if head.startswith(magic):
            if kind == "RIFF" and head[8:12] != b"WEBP":
                continue
            return kind
    text_head = head[:512].lstrip().lower()
    if text_head.startswith((b"<!doctype html", b"<html", b"<head", b"<body")):
        return "html"
    return None


def expected_kind(ext: str) -> set[str]:
    if ext == "pdf":
        return {"pdf"}
    if ext in {"jpg", "jpeg"}:
        return {"jpg"}
    if ext == "png":
        return {"png"}
    if ext == "webp":
        return {"webp"}
    if ext == "bmp":
        return {"bmp"}
    if ext in {"tif", "tiff"}:
        return {"tif"}
    if ext in {"docx", "xlsx", "pptx", "odt", "ods", "odp"}:
        return {"office"}
    if ext in {"doc", "xls", "ppt"}:
        return {"ole"}
    if ext in {"html", "htm", "txt"}:
        return {"html", "text"}
    return set()


async def validate_upload(file: UploadFile, index: int = 0) -> tuple[str, bytes]:
    """Validate one upload and return (safe extension, first bytes)."""
    filename = safe_filename(file.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in config.ALLOWED_EXTENSIONS:
        raise ToolError(
            f'"{filename}" memiliki format .{ext or "tanpa ekstensi"} yang tidak didukung.',
            "unsupported_format",
        )

    declared = (file.content_type or "").split(";")[0].strip().lower()
    allowed_mime = config.MIME_BY_EXTENSION.get(ext, set())
    if declared and declared not in {"application/octet-stream", "binary/octet-stream", ""}:
        if allowed_mime and declared not in allowed_mime:
            raise ToolError(
                f'Jenis file "{filename}" tidak sesuai dengan ekstensinya.', "mime_mismatch"
            )

    head = await file.read(512)
    await file.seek(0)
    kind = sniff_kind(head)
    accepted = expected_kind(ext)
    if kind not in accepted and not (kind is None and "text" in accepted):
        raise ToolError(
            f'Isi file "{filename}" tidak valid atau rusak.', "invalid_content"
        )

    size = 0
    while True:
        chunk = await file.read(1024 * 1024)
        if not chunk:
            break
        size += len(chunk)
        if size > config.MAX_FILE_SIZE:
            raise ToolError(
                f'"{filename}" melebihi batas ukuran {config.MAX_FILE_SIZE // (1024 * 1024)} MB.',
                "file_too_large",
            )
    await file.seek(0)
    if size == 0:
        raise ToolError(f'"{filename}" kosong.', "empty_file")
    return ext, head


def validate_count(files: list[UploadFile]) -> None:
    if not files:
        raise ToolError("Silakan unggah minimal satu file.", "no_files")
    if len(files) > config.MAX_FILES:
        raise ToolError(f"Maksimal {config.MAX_FILES} file per proses.", "too_many_files")


def parse_pages(value: str | None, total: int) -> list[int]:
    """Parse strings like '1-3,5,8-' into zero-based page indexes."""
    if not value or not value.strip():
        return list(range(total))
    result: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            left, _, right = part.partition("-")
            try:
                start = int(left) if left.strip() else 1
                end = int(right) if right.strip() else total
            except ValueError:
                raise ToolError(f"Rentang halaman tidak valid: {part}", "invalid_pages")
            if start < 1 or end < start:
                raise ToolError(f"Rentang halaman tidak valid: {part}", "invalid_pages")
            for page in range(start, min(end, total) + 1):
                result.add(page - 1)
        else:
            try:
                page = int(part)
            except ValueError:
                raise ToolError(f"Nomor halaman tidak valid: {part}", "invalid_pages")
            if page < 1 or page > total:
                raise ToolError(f"Halaman {page} tidak tersedia.", "invalid_pages")
            result.add(page - 1)
    if not result:
        raise ToolError("Tidak ada halaman yang dipilih.", "invalid_pages")
    return sorted(result)
