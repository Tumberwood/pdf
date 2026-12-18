from __future__ import annotations

import io
import time

import fitz
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.services.ocr import tesseract_ready
from tests.test_phase1 import make_pdf, run_job


def make_scan_image() -> bytes:
    image = Image.new("RGB", (600, 800), "white")
    image.paste((20, 30, 60), (80, 80, 500, 200))
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def test_repair_optimize_extract_text_compare_scan():
    with TestClient(app) as client:
        original = make_pdf(2, "Teks Uji")

        repaired = run_job(client, "repair", [("files", ("doc.pdf", original, "application/pdf"))])
        with fitz.open(stream=client.get(f"/api/jobs/{repaired['id']}/download").content, filetype="pdf") as doc:
            assert doc.page_count == 2

        optimized = run_job(client, "optimize", [("files", ("doc.pdf", original, "application/pdf"))])
        with fitz.open(stream=client.get(f"/api/jobs/{optimized['id']}/download").content, filetype="pdf") as doc:
            assert doc.page_count == 2

        extracted = run_job(client, "extract-text", [("files", ("doc.pdf", original, "application/pdf"))], {"header": "true"})
        content = client.get(f"/api/jobs/{extracted['id']}/download").content.decode("utf-8")
        assert "Teks Uji page 1" in content
        assert "Halaman 2" in content

        other = make_pdf(2, "Teks Berbeda")
        compared = run_job(client, "compare", [
            ("files", ("a.pdf", original, "application/pdf")),
            ("files", ("b.pdf", other, "application/pdf")),
        ])
        report = client.get(f"/api/jobs/{compared['id']}/download").content
        with fitz.open(stream=report, filetype="pdf") as doc:
            text = "".join(page.get_text() for page in doc)
            assert "LAPORAN PERBANDINGAN" in text
            assert "Total halaman berbeda: 2" in text

        scan = run_job(client, "scan-to-pdf", [
            ("files", ("scan1.png", make_scan_image(), "image/png")),
            ("files", ("scan2.png", make_scan_image(), "image/png")),
        ], {"mode": "blackwhite", "contrast": "1.4"})
        with fitz.open(stream=client.get(f"/api/jobs/{scan['id']}/download").content, filetype="pdf") as doc:
            assert doc.page_count == 2


def test_ocr_reports_clear_status():
    with TestClient(app) as client:
        response = client.post(
            "/api/jobs/ocr",
            files={"files": ("doc.pdf", make_pdf(1), "application/pdf")},
            data={"options": '{"language": "eng"}'},
        )
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        deadline = time.time() + 90
        state = {}
        while time.time() < deadline:
            state = client.get(f"/api/jobs/{job_id}").json()
            if state["status"] in {"done", "error"}:
                break
            time.sleep(0.25)
        assert state["status"] in {"done", "error"}
        if tesseract_ready():
            assert state["status"] == "done"
        else:
            assert state["error"]["code"] == "ocr_unavailable"
            assert "Tesseract" in state["error"]["message"]
