from __future__ import annotations

import json
import os
import shutil
import threading
import time
import uuid
from pathlib import Path

from app import config


def job_dir(job_id: str) -> Path:
    path = (config.JOBS_DIR / job_id).resolve()
    if path.parent != config.JOBS_DIR or not path.name or path.name in {".", ".."}:
        raise ValueError("Invalid job id")
    return path


def create_job_dir(tool: str) -> tuple[str, Path]:
    job_id = str(uuid.uuid4())
    path = job_dir(job_id)
    (path / "input").mkdir(parents=True)
    (path / "output").mkdir()
    write_json(path / "state.json", {
        "id": job_id,
        "tool": tool,
        "status": "queued",
        "progress": 0,
        "message": "Menyiapkan pekerjaan",
        "created_at": time.time(),
        "inputs": [],
        "options": {},
        "output": None,
        "error": None,
        "filename": None,
    })
    return job_id, path


def write_json(path: Path, payload: dict) -> None:
    """Atomically write JSON so readers never see partial content.

    Windows cannot replace a file that another process is reading, so writes
    are retried briefly with a process-specific temporary name.
    """
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    for attempt in range(12):
        try:
            with tmp.open("w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.02 * (attempt + 1))
        finally:
            if tmp.exists():
                try:
                    tmp.unlink()
                except PermissionError:
                    pass
    # Last resort: a direct write still leaves readers with valid JSON.
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False)


def read_json(path: Path) -> dict | None:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


class CleanupService:
    def __init__(self) -> None:
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.on_expire = None

    def start(self, on_expire) -> None:
        self.on_expire = on_expire
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="pdfstudio-cleanup", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def sweep(self) -> None:
        now = time.time()
        if not config.JOBS_DIR.exists():
            return
        entries: list[tuple[float, Path]] = []
        for path in config.JOBS_DIR.iterdir():
            if not path.is_dir():
                continue
            state = read_json(path / "state.json") or {}
            created = state.get("created_at", path.stat().st_mtime)
            age = now - float(created)
            if age >= config.JOB_TTL_SECONDS:
                entries.append((age, path))
        for _, path in sorted(entries, reverse=True):
            if self.on_expire:
                self.on_expire(path.name)
            shutil.rmtree(path, ignore_errors=True)

        # Keep only the newest finished jobs on disk.
        finished = []
        for path in config.JOBS_DIR.iterdir():
            if path.is_dir():
                state = read_json(path / "state.json") or {}
                if state.get("status") in {"done", "error"}:
                    finished.append((float(state.get("created_at", 0)), path))
        finished.sort(reverse=True)
        for _, path in finished[config.MAX_KEPT_OUTPUTS:]:
            if self.on_expire:
                self.on_expire(path.name)
            shutil.rmtree(path, ignore_errors=True)

    def _run(self) -> None:
        while not self._stop.wait(config.CLEANUP_INTERVAL_SECONDS):
            try:
                self.sweep()
            except Exception:
                pass


cleanup_service = CleanupService()
