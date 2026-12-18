from __future__ import annotations

import io
import time
import zipfile
from pathlib import Path

import fitz
from fastapi.testclient import TestClient

from app.main import app


def make_pdf(pages: int = 3, label: str = "Doc") -> bytes:
    doc = fitz.open()
    for index in range(pages):
        page = doc.new_page(width=595, height=842)
        page.insert_text((72, 90), f"{label} page {index + 1}", fontsize=16)
    data = doc.tobytes()
    doc.close()
    return data


def run_job(client: TestClient, tool: str, files: dict, options: dict | None = None) -> dict:
    response = client.post(
        f"/api/jobs/{tool}",
        files=files,
        data={"options": __import__("json").dumps(options or {})},
    )
    assert response.status_code == 200, response.text
    job_id = response.json()["job_id"]
    deadline = time.time() + 25
    while time.time() < deadline:
        state = client.get(f"/api/jobs/{job_id}").json()
        if state["status"] in {"done", "error"}:
            assert state["status"] == "done", state
            return state
        time.sleep(0.2)
    raise AssertionError("Job timeout")


def test_health_and_tools():
    with TestClient(app) as client:
        assert client.get("/api/health").json()["status"] == "ok"
        tools = client.get("/api/tools").json()
        assert {"merge", "split", "compress", "rotate"} <= tools.keys()


def test_merge_split_rotate_compress():
    with TestClient(app) as client:
        files = [
            ("files", ("a.pdf", make_pdf(3, "A"), "application/pdf")),
            ("files", ("b.pdf", make_pdf(2, "B"), "application/pdf")),
        ]
        merged = run_job(client, "merge", files)
        download = client.get(f"/api/jobs/{merged['id']}/download")
        assert download.status_code == 200
        with fitz.open(stream=download.content, filetype="pdf") as doc:
            assert doc.page_count == 5
            assert "A page 1" in doc[0].get_text()
            assert "B page 2" in doc[4].get_text()

        split = run_job(
            client,
            "split",
            [("files", ("doc.pdf", make_pdf(4), "application/pdf"))],
            {"mode": "ranges", "ranges": "1-2,4"},
        )
        payload = client.get(f"/api/jobs/{split['id']}/download").content
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            assert len(archive.namelist()) == 2
            with fitz.open(stream=archive.read(archive.namelist()[0]), filetype="pdf") as doc:
                assert doc.page_count == 2

        rotated = run_job(
            client,
            "rotate",
            [("files", ("doc.pdf", make_pdf(3), "application/pdf"))],
            {"angle": "90", "pages": "2"},
        )
        with fitz.open(stream=client.get(f"/api/jobs/{rotated['id']}/download").content, filetype="pdf") as doc:
            assert [doc[i].rotation for i in range(3)] == [0, 90, 0]

        compressed = run_job(
            client,
            "compress",
            [("files", ("doc.pdf", make_pdf(3), "application/pdf"))],
            {"level": "medium"},
        )
        result = client.get(f"/api/jobs/{compressed['id']}/download").content
        with fitz.open(stream=result, filetype="pdf") as doc:
            assert doc.page_count == 3
            assert "Doc page 1" in doc[0].get_text()


def test_preview_and_validation():
    with TestClient(app) as client:
        response = client.post(
            "/api/preview",
            files={"file": ("doc.pdf", make_pdf(2), "application/pdf")},
        )
        assert response.status_code == 200, response.text
        preview_id = response.json()["preview_id"]
        info = client.get(f"/api/preview/{preview_id}/info").json()
        assert info["page_count"] == 2
        image = client.get(f"/api/preview/{preview_id}/page/1")
        assert image.status_code == 200 and image.content.startswith(b"\x89PNG")

        bad = client.post(
            "/api/jobs/merge",
            files={"files": ("fake.pdf", b"not a pdf", "application/pdf")},
        )
        assert bad.status_code == 400

        wrong = client.post(
            "/api/jobs/merge",
            files={"files": ("image.png", b"\x89PNG\r\n\x1a\n" + b"0" * 40, "image/png")},
        )
        assert wrong.status_code == 400
