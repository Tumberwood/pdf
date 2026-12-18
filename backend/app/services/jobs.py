from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

import psutil

from app import config
from app.services import storage
from app.utils.errors import ToolError


class JobManager:
    def __init__(self) -> None:
        self._processes: dict[str, subprocess.Popen] = {}
        self._started: dict[str, float] = {}
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._monitor, name="pdfstudio-jobs", daemon=True)
        self._thread.start()

    def create(
        self,
        tool: str,
        files: list[tuple[str, Path]],
        options: dict,
        inputs_meta: list[dict],
    ) -> str:
        with self._lock:
            active = sum(
                1 for process in self._processes.values() if process.poll() is None
            )
        if active >= config.MAX_CONCURRENT_JOBS:
            raise ToolError(
                "Server sedang memproses banyak berkas. Coba lagi beberapa saat.",
                "server_busy",
            )
        job_id, path = storage.create_job_dir(tool)
        state = storage.read_json(path / "state.json") or {}
        state["inputs"] = inputs_meta
        state["options"] = options
        state["filename"] = inputs_meta[0]["name"] if inputs_meta else None
        storage.write_json(path / "state.json", state)

        for index, (original_name, source) in enumerate(files):
            ext = source.suffix.lower()
            destination = path / "input" / f"{index:02d}_{original_name}"
            os.replace(source, destination)

        request = {
            "job_id": job_id,
            "tool": tool,
            "options": options,
            "inputs": [p.name for p in sorted((path / "input").iterdir())],
        }
        storage.write_json(path / "request.json", request)

        env = os.environ.copy()
        env["PYTHONPATH"] = str(config.BASE_DIR) + os.pathsep + env.get("PYTHONPATH", "")
        env["PDFSTUDIO_JOBS_DIR"] = str(config.JOBS_DIR)
        process = subprocess.Popen(
            [sys.executable, "-m", "app.worker", job_id],
            cwd=str(config.BASE_DIR),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            worker = psutil.Process(process.pid)
            if os.name == "nt":
                worker.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
            else:
                worker.nice(10)
        except (psutil.Error, OSError, ValueError):
            pass
        with self._lock:
            self._processes[job_id] = process
            self._started[job_id] = time.time()
        return job_id

    def stop(self, job_id: str) -> None:
        with self._lock:
            process = self._processes.pop(job_id, None)
            self._started.pop(job_id, None)
        if process and process.poll() is None:
            try:
                parent = psutil.Process(process.pid)
                for child in parent.children(recursive=True):
                    child.kill()
                parent.kill()
            except psutil.Error:
                process.kill()

    def get(self, job_id: str) -> dict:
        path = storage.job_dir(job_id)
        state = storage.read_json(path / "state.json")
        if state is None:
            raise ToolError("Pekerjaan tidak ditemukan atau sudah kedaluwarsa.", "job_not_found")
        progress = storage.read_json(path / "progress.json") or {}
        state["progress"] = int(progress.get("progress", state.get("progress", 0)))
        state["message"] = progress.get("message", state.get("message", ""))
        result = storage.read_json(path / "output" / "result.json")
        if result and state["status"] != "error":
            state["status"] = "done"
            state["progress"] = 100
            state["message"] = "Selesai"
            state["output"] = {
                "filename": result["filename"],
                "size": result.get("size", 0),
            }
        error = storage.read_json(path / "output" / "error.json")
        if error:
            state["status"] = "error"
            state["error"] = {
                "message": error.get("message", "Pemrosesan gagal."),
                "code": error.get("code", "processing_error"),
            }
            state["message"] = state["error"]["message"]
        return state

    def download_path(self, job_id: str) -> Path:
        state = self.get(job_id)
        if state["status"] != "done" or not state.get("output"):
            raise ToolError("Hasil belum tersedia.", "result_not_ready")
        path = (storage.job_dir(job_id) / "output" / state["output"]["filename"]).resolve()
        if path.parent != (storage.job_dir(job_id) / "output").resolve() or not path.is_file():
            raise ToolError("Berkas hasil tidak ditemukan.", "result_not_found")
        return path

    def _monitor(self) -> None:
        while True:
            time.sleep(0.35)
            with self._lock:
                active = list(self._processes.items())
            for job_id, process in active:
                started = self._started.get(job_id, time.time())
                elapsed = time.time() - started
                path = storage.job_dir(job_id)
                if process.poll() is not None:
                    with self._lock:
                        self._processes.pop(job_id, None)
                        self._started.pop(job_id, None)
                    shutil.rmtree(path / "input", ignore_errors=True)
                    if not (path / "output" / "result.json").exists() and not (
                        path / "output" / "error.json"
                    ).exists():
                        storage.write_json(path / "output" / "error.json", {
                            "message": "Pemrosesan berhenti tidak terduga.",
                            "code": "process_crashed",
                        })
                    continue
                if elapsed > config.PROCESS_TIMEOUT_SECONDS:
                    self.stop(job_id)
                    storage.write_json(path / "output" / "error.json", {
                        "message": "Waktu pemrosesan habis. Coba dengan file yang lebih kecil.",
                        "code": "timeout",
                    })
                    continue
                try:
                    rss = psutil.Process(process.pid).memory_info().rss
                    if rss > config.PROCESS_MEMORY_MB * 1024 * 1024:
                        self.stop(job_id)
                        storage.write_json(path / "output" / "error.json", {
                            "message": "Memori pemrosesan melebihi batas. Coba dengan file yang lebih kecil.",
                            "code": "memory_limit",
                        })
                except psutil.Error:
                    pass


job_manager = JobManager()
