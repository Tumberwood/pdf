from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
JOBS_DIR = Path(os.getenv("PDFSTUDIO_JOBS_DIR", BASE_DIR / "storage" / "jobs")).resolve()
JOBS_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = int(os.getenv("PDFSTUDIO_MAX_FILE_SIZE", 60 * 1024 * 1024))
MAX_TOTAL_SIZE = int(os.getenv("PDFSTUDIO_MAX_TOTAL_SIZE", 180 * 1024 * 1024))
MAX_FILES = int(os.getenv("PDFSTUDIO_MAX_FILES", 20))
MAX_PAGES = int(os.getenv("PDFSTUDIO_MAX_PAGES", 500))
JOB_TTL_SECONDS = int(os.getenv("PDFSTUDIO_JOB_TTL", 30 * 60))
CLEANUP_INTERVAL_SECONDS = int(os.getenv("PDFSTUDIO_CLEANUP_INTERVAL", 60))
PROCESS_TIMEOUT_SECONDS = int(os.getenv("PDFSTUDIO_PROCESS_TIMEOUT", 180))
PROCESS_MEMORY_MB = int(os.getenv("PDFSTUDIO_PROCESS_MEMORY_MB", 1200))
MAX_CONCURRENT_JOBS = int(os.getenv("PDFSTUDIO_MAX_CONCURRENT_JOBS", 2))
MAX_IMAGE_PIXELS = 80_000_000

ALLOWED_EXTENSIONS = {
    "pdf",
    "doc",
    "docx",
    "xls",
    "xlsx",
    "ppt",
    "pptx",
    "jpg",
    "jpeg",
    "png",
    "webp",
    "bmp",
    "tif",
    "tiff",
    "html",
    "htm",
    "txt",
}

MIME_BY_EXTENSION = {
    "pdf": {"application/pdf", "application/x-pdf"},
    "doc": {"application/msword"},
    "docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
    "xls": {"application/vnd.ms-excel"},
    "xlsx": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"},
    "ppt": {"application/vnd.ms-powerpoint"},
    "pptx": {"application/vnd.openxmlformats-officedocument.presentationml.presentation"},
    "jpg": {"image/jpeg"},
    "jpeg": {"image/jpeg"},
    "png": {"image/png"},
    "webp": {"image/webp"},
    "bmp": {"image/bmp"},
    "tif": {"image/tiff"},
    "tiff": {"image/tiff"},
    "html": {"text/html", "application/xhtml+xml"},
    "htm": {"text/html"},
    "txt": {"text/plain"},
}

MAX_KEPT_OUTPUTS = int(os.getenv("PDFSTUDIO_MAX_KEPT_OUTPUTS", 100))
