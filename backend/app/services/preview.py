from __future__ import annotations

import os
import shutil
import time
import uuid
from pathlib import Path

import fitz

from app import config
from app.services import storage
from app.utils.errors import ToolError


class PreviewService:
    def create(self, source: Path, filename: str | None) -> str:
        preview_id = str(uuid.uuid4())
        path = storage.job_dir(preview_id)
        (path / "pages").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path / "document.pdf")
        storage.write_json(path / "state.json", {
            "id": preview_id,
            "tool": "preview",
            "status": "done",
            "progress": 100,
            "message": "Pratinjau",
            "created_at": time.time(),
            "inputs": [],
            "options": {},
            "output": None,
            "error": None,
            "filename": filename,
        })
        with fitz.open(path / "document.pdf") as doc:
            if doc.needs_pass:
                shutil.rmtree(path, ignore_errors=True)
                raise ToolError("PDF dilindungi password.", "password_required")
            if doc.page_count > config.MAX_PAGES:
                shutil.rmtree(path, ignore_errors=True)
                raise ToolError("PDF terlalu banyak halaman untuk dipratinkan.", "too_many_pages")
            count = doc.page_count
        storage.write_json(path / "info.json", {"page_count": count})
        return preview_id

    def info(self, preview_id: str) -> dict:
        path = storage.job_dir(preview_id)
        info = storage.read_json(path / "info.json")
        if not info:
            raise ToolError("Pratinjau tidak ditemukan atau sudah kedaluwarsa.", "preview_not_found")
        return info

    def render(self, preview_id: str, number: int, thumb: bool = True) -> Path:
        info = self.info(preview_id)
        if number < 1 or number > info["page_count"]:
            raise ToolError("Nomor halaman tidak tersedia.", "invalid_pages")
        path = storage.job_dir(preview_id)
        label = "thumb" if thumb else "full"
        target = path / "pages" / f"{label}_{number}.png"
        if target.exists():
            return target
        with fitz.open(path / "document.pdf") as doc:
            page = doc[number - 1]
            zoom = 0.85 if thumb else 1.6
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
            tmp = target.with_suffix(".png.tmp")
            pix.save(tmp, output="png")
            os.replace(tmp, target)
        return target


preview_service = PreviewService()
