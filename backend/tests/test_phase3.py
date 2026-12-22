from __future__ import annotations

import io

import fitz
from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter

from app.main import app
from tests.test_phase1 import make_pdf, run_job


def encrypted_pdf() -> bytes:
    reader = PdfReader(io.BytesIO(make_pdf(2)))
    writer = PdfWriter()
    writer.append(reader)
    writer.encrypt("rahasia123", algorithm="AES-256")
    stream = io.BytesIO()
    writer.write(stream)
    return stream.getvalue()


def download_pdf(client: TestClient, job: dict) -> bytes:
    return client.get(f"/api/jobs/{job['id']}/download").content


def test_organize_remove_extract():
    with TestClient(app) as client:
        original = make_pdf(4, "P")

        organized = run_job(client, "organize", [("files", ("doc.pdf", original, "application/pdf"))], {"order": "4,1,3,2"})
        with fitz.open(stream=download_pdf(client, organized), filetype="pdf") as doc:
            assert doc.page_count == 4
            assert "P page 4" in doc[0].get_text()

        # pages = halaman yang DIPERTAHANKAN (centang = simpan)
        removed = run_job(client, "remove", [("files", ("doc.pdf", original, "application/pdf"))], {"pages": "1,3"})
        with fitz.open(stream=download_pdf(client, removed), filetype="pdf") as doc:
            assert doc.page_count == 2
            text = "".join(page.get_text() for page in doc)
            assert "P page 1" in text
            assert "P page 3" in text
            assert "P page 2" not in text
            assert "P page 4" not in text

        extracted = run_job(client, "extract", [("files", ("doc.pdf", original, "application/pdf"))], {"pages": "2-3"})
        with fitz.open(stream=download_pdf(client, extracted), filetype="pdf") as doc:
            assert doc.page_count == 2
            assert "P page 2" in doc[0].get_text()


def test_edit_tools():
    with TestClient(app) as client:
        original = make_pdf(2, "E")

        numbered = run_job(client, "page-numbers", [("files", ("doc.pdf", original, "application/pdf"))], {"position": "bottom-center", "start": 5, "prefix": "Hal "})
        with fitz.open(stream=download_pdf(client, numbered), filetype="pdf") as doc:
            assert "Hal 5" in doc[0].get_text()

        watermarked = run_job(client, "watermark", [("files", ("doc.pdf", original, "application/pdf"))], {"text": "RAHASIA", "fontSize": "30", "opacity": "0.3", "angle": "0"})
        with fitz.open(stream=download_pdf(client, watermarked), filetype="pdf") as doc:
            assert "RAHASIA" in doc[0].get_text()

        signed = run_job(client, "sign", [("files", ("doc.pdf", original, "application/pdf"))], {"text": "Andi Pratama", "position": "bottom-right", "fontSize": "14"})
        with fitz.open(stream=download_pdf(client, signed), filetype="pdf") as doc:
            assert "Andi Pratama" in doc[0].get_text()

        cropped = run_job(client, "crop", [("files", ("doc.pdf", original, "application/pdf"))], {"top": "40", "bottom": "40", "left": "30", "right": "30"})
        with fitz.open(stream=download_pdf(client, cropped), filetype="pdf") as doc:
            assert doc[0].cropbox.width < doc[0].rect.width or doc[0].rect.width == 595 - 60

        metadata = run_job(client, "metadata", [("files", ("doc.pdf", original, "application/pdf"))], {"title": "Laporan Baru", "author": "PDF Studio"})
        with fitz.open(stream=download_pdf(client, metadata), filetype="pdf") as doc:
            assert doc.metadata["title"] == "Laporan Baru"
            assert doc.metadata["author"] == "PDF Studio"


def test_protect_and_unlock():
    with TestClient(app) as client:
        protected = run_job(client, "protect", [("files", ("doc.pdf", make_pdf(2), "application/pdf"))], {"password": "rahasia123"})
        payload = download_pdf(client, protected)
        reader = PdfReader(io.BytesIO(payload))
        assert reader.is_encrypted
        assert reader.decrypt("rahasia123")

        unlocked = run_job(client, "unlock", [("files", ("locked.pdf", payload, "application/pdf"))], {"password": "rahasia123"})
        with fitz.open(stream=download_pdf(client, unlocked), filetype="pdf") as doc:
            assert doc.page_count == 2
            assert not doc.needs_pass

        wrong = client.post(
            "/api/jobs/unlock",
            files={"files": ("locked.pdf", payload, "application/pdf")},
            data={"options": '{"password": "salah"}'},
        )
        job_id = wrong.json()["job_id"]
        import time
        for _ in range(50):
            state = client.get(f"/api/jobs/{job_id}").json()
            if state["status"] != "processing" and state["status"] != "queued":
                break
            time.sleep(0.1)
        assert state["status"] == "error"
        assert state["error"]["code"] == "invalid_password"
