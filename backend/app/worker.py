from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

from app import config
from app.services import storage
from app.services.registry import get_spec
from app.utils.errors import ToolError


class Reporter:
    def __init__(self, path: Path):
        self.path = path

    def __call__(self, value: int, message: str) -> None:
        storage.write_json(self.path, {
            "progress": max(0, min(100, int(value))),
            "message": message,
        })


def main() -> int:
    if len(sys.argv) != 2:
        return 2
    job_id = sys.argv[1]
    path = storage.job_dir(job_id)
    request = storage.read_json(path / "request.json")
    if not request:
        return 2

    progress_path = path / "progress.json"
    report = Reporter(progress_path)
    report(5, "Memulai pemrosesan")
    try:
        spec = get_spec(request["tool"])
        module = __import__(f"app.services.{spec.handler}", fromlist=["run"])
        inputs = [path / "input" / name for name in request["inputs"]]
        for input_path in inputs:
            if input_path.parent.resolve() != (path / "input").resolve():
                raise ToolError("Nama file tidak valid.", "invalid_input")
        result_path = module.run(inputs, request.get("options", {}), path / "output", report)
        result_path = Path(result_path).resolve()
        if result_path.parent != (path / "output").resolve() or not result_path.is_file():
            raise ToolError("Tool tidak menghasilkan berkas yang valid.", "invalid_result")
        storage.write_json(path / "output" / "result.json", {
            "filename": result_path.name,
            "size": result_path.stat().st_size,
        })
        report(100, "Selesai")
        return 0
    except ToolError as exc:
        storage.write_json(path / "output" / "error.json", {
            "message": exc.message,
            "code": exc.code,
        })
    except Exception as exc:  # noqa: BLE001 - worker must always report a safe error
        traceback.print_exc()
        storage.write_json(path / "output" / "error.json", {
            "message": f"Pemrosesan gagal: {type(exc).__name__}. Periksa format file Anda.",
            "code": "processing_error",
        })
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
