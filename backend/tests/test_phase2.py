from __future__ import annotations

import io
import time
import zipfile

import fitz
from docx import Document
from fastapi.testclient import TestClient
from openpyxl import Workbook
from PIL import Image
from pptx import Presentation

from app.main import app
from tests.test_phase1 import make_pdf, run_job


def make_docx() -> bytes:
    doc = Document()
    doc.add_paragraph("Laporan Konversi")
    doc.add_paragraph("Halo dari PDF Studio")
    stream = io.BytesIO()
    doc.save(stream)
    return stream.getvalue()


def make_xlsx() -> bytes:
    book = Workbook()
    sheet = book.active
    sheet.title = "Data"
    sheet.append(["Nama", "Nilai"])
    sheet.append(["Alpha", 10])
    sheet.append(["Beta", 20])
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


def make_pptx() -> bytes:
    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[1])
    slide.shapes.title.text = "Presentasi Uji"
    stream = io.BytesIO()
    presentation.save(stream)
    return stream.getvalue()


def make_png() -> bytes:
    image = Image.new("RGB", (400, 300), "white")
    image.paste((30, 90, 200), (40, 40, 200, 160))
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def test_pdf_to_word_and_excel():
    with TestClient(app) as client:
        word = run_job(client, "pdf-to-word", [("files", ("doc.pdf", make_pdf(2), "application/pdf"))])
        data = client.get(f"/api/jobs/{word['id']}/download").content
        assert data[:2] == b"PK" or data[:5] == b"<?xml"
        excel = run_job(client, "pdf-to-excel", [("files", ("doc.pdf", make_pdf(2), "application/pdf"))])
        data = client.get(f"/api/jobs/{excel['id']}/download").content
        assert data[:2] == b"PK"


def test_office_to_pdf_conversions():
    with TestClient(app) as client:
        cases = [
            ("word-to-pdf", "doc.docx", make_docx(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
            ("excel-to-pdf", "data.xlsx", make_xlsx(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
            ("powerpoint-to-pdf", "slide.pptx", make_pptx(), "application/vnd.openxmlformats-officedocument.presentationml.presentation"),
            ("html-to-pdf", "page.html", b"<html><body><h1>Halo PDF Studio</h1></body></html>", "text/html"),
        ]
        for tool, name, content, mime in cases:
            result = run_job(client, tool, [("files", (name, content, mime))])
            pdf = client.get(f"/api/jobs/{result['id']}/download").content
            with fitz.open(stream=pdf, filetype="pdf") as doc:
                assert doc.page_count >= 1
                joined = " ".join(page.get_text() for page in doc)
                assert joined.strip(), f"{tool} menghasilkan PDF kosong"


def test_image_conversions():
    with TestClient(app) as client:
        to_pdf = run_job(client, "jpg-to-pdf", [
            ("files", ("one.png", make_png(), "image/png")),
            ("files", ("two.png", make_png(), "image/png")),
        ], {"pageSize": "a4", "orientation": "auto"})
        pdf = client.get(f"/api/jobs/{to_pdf['id']}/download").content
        with fitz.open(stream=pdf, filetype="pdf") as doc:
            assert doc.page_count == 2

        to_jpg = run_job(client, "pdf-to-jpg", [("files", ("doc.pdf", make_pdf(2), "application/pdf"))], {"dpi": "96"})
        payload = client.get(f"/api/jobs/{to_jpg['id']}/download").content
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            names = archive.namelist()
            assert len(names) == 2
            assert all(name.endswith(".jpg") for name in names)

        ppt = run_job(client, "pdf-to-powerpoint", [("files", ("doc.pdf", make_pdf(2), "application/pdf"))])
        pptx = client.get(f"/api/jobs/{ppt['id']}/download").content
        assert pptx[:2] == b"PK"
