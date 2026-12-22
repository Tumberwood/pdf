from __future__ import annotations

import json
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import config
from app.services import storage
from app.services.jobs import job_manager
from app.services.preview import preview_service
from app.services.registry import get_spec
from app.utils.errors import ToolError
from app.utils.validation import validate_count, validate_upload


@asynccontextmanager
async def lifespan(app: FastAPI):
    job_manager.start()
    storage.cleanup_service.start(job_manager.stop)
    storage.cleanup_service.sweep()
    yield
    storage.cleanup_service.stop()


app = FastAPI(title="PDF Studio API", version="1.0.0", lifespan=lifespan)


@app.exception_handler(ToolError)
async def tool_error_handler(request, exc: ToolError):
    return JSONResponse(
        status_code=400,
        content={"detail": exc.message, "code": exc.code},
    )


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pdf-studio"}


@app.get("/api/tools")
def tools():
    from app.services.registry import SPECS

    return {
        slug: {
            "name": spec.name,
            "extensions": sorted(spec.extensions),
            "min_files": spec.min_files,
            "max_files": spec.max_files,
            "multiple": spec.multiple,
        }
        for slug, spec in SPECS.items()
    }


@app.post("/api/jobs/{tool}")
async def create_job(
    tool: str,
    files: list[UploadFile] = File(default=[]),
    options: str = Form(default="{}"),
):
    spec = get_spec(tool)
    validate_count(files)
    if len(files) < spec.min_files:
        raise ToolError(f"Tool ini membutuhkan minimal {spec.min_files} file.", "not_enough_files")
    if len(files) > spec.max_files:
        raise ToolError(f"Tool ini menerima maksimal {spec.max_files} file.", "too_many_files")
    if not spec.multiple and len(files) > 1:
        raise ToolError("Tool ini menerima satu file per proses.", "too_many_files")

    try:
        parsed_options = json.loads(options)
        if not isinstance(parsed_options, dict):
            raise ValueError
    except (TypeError, ValueError):
        raise ToolError("Pengaturan tidak valid.", "invalid_options")

    total_size = 0
    prepared: list[tuple[str, Path]] = []
    meta: list[dict] = []
    try:
        for index, upload in enumerate(files):
            ext, _ = await validate_upload(upload, index)
            if ext not in spec.extensions:
                raise ToolError(
                    f'Tool ini tidak menerima file .{ext}.', "unsupported_format"
                )
            temp = config.JOBS_DIR / f"upload_{uuid.uuid4().hex}.{ext}"
            with temp.open("wb") as handle:
                while chunk := await upload.read(1024 * 1024):
                    total_size += len(chunk)
                    if total_size > config.MAX_TOTAL_SIZE:
                        raise ToolError(
                            "Total ukuran file melebihi batas.", "file_too_large"
                        )
                    handle.write(chunk)
            safe_name = upload.filename or f"document.{ext}"
            prepared.append((safe_name, temp))
            meta.append({"name": safe_name, "size": temp.stat().st_size})
        job_id = job_manager.create(tool, prepared, parsed_options, meta)
        return {"job_id": job_id, "status": "queued"}
    except Exception:
        for _, temp in prepared:
            temp.unlink(missing_ok=True)
        raise


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    return job_manager.get(job_id)


@app.get("/api/jobs/{job_id}/download")
def download_job(job_id: str):
    path = job_manager.download_path(job_id)
    state = job_manager.get(job_id)
    return FileResponse(
        path,
        filename=state["output"]["filename"],
        media_type="application/octet-stream",
    )


@app.get("/api/jobs/{job_id}/file")
def view_job(job_id: str):
    path = job_manager.download_path(job_id)
    state = job_manager.get(job_id)
    return FileResponse(
        path,
        media_type="application/pdf",
        content_disposition_type="inline",
        headers={"Content-Disposition": f'inline; filename="{state["output"]["filename"]}"'},
    )


@app.post("/api/preview")
async def create_preview(file: UploadFile = File(...)):
    ext, _ = await validate_upload(file)
    if ext != "pdf":
        raise ToolError("Pratinjau hanya tersedia untuk PDF.", "unsupported_format")
    temp = config.JOBS_DIR / f"preview_upload.{ext}"
    with temp.open("wb") as handle:
        while chunk := await file.read(1024 * 1024):
            handle.write(chunk)
    try:
        preview_id = preview_service.create(temp, file.filename)
    finally:
        temp.unlink(missing_ok=True)
    return {"preview_id": preview_id}


@app.get("/api/preview/{preview_id}/info")
def preview_info(preview_id: str):
    return preview_service.info(preview_id)


@app.get("/api/preview/{preview_id}/page/{number}")
def preview_page(preview_id: str, number: int, thumb: bool = True):
    path = preview_service.render(preview_id, number, thumb)
    return FileResponse(path, media_type="image/png")


@app.get("/{full_path:path}")
def spa(full_path: str):
    dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
    index = dist / "index.html"
    if index.is_file():
        candidate = (dist / full_path).resolve()
        if candidate.is_file() and candidate.is_relative_to(dist.resolve()):
            return FileResponse(candidate)
        return FileResponse(index)
    return JSONResponse(
        status_code=404,
        content={"detail": "Frontend belum dibangun. Jalankan npm run build di folder frontend."},
    )
