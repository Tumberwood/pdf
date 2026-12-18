from __future__ import annotations

import html
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.utils.errors import ToolError

FONT = "Helvetica"


def _register_font() -> None:
    global FONT
    candidates = [
        os.getenv("PDFSTUDIO_FONT"),
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                name = "StudioFont"
                pdfmetrics.registerFont(TTFont(name, candidate))
                FONT = name
                return
            except Exception:
                continue


_register_font()


def find_libreoffice() -> str | None:
    configured = os.getenv("PDFSTUDIO_LIBREOFFICE")
    if configured and Path(configured).is_file():
        return configured
    for name in ("soffice", "libreoffice", "soffice.exe"):
        found = shutil.which(name)
        if found:
            return found
    for candidate in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/usr/bin/soffice",
    ):
        if Path(candidate).is_file():
            return candidate
    return None


def libreoffice_convert(source: Path, output_dir: Path, target_ext: str = "pdf", timeout: int = 120) -> Path | None:
    binary = find_libreoffice()
    if not binary:
        return None
    with tempfile.TemporaryDirectory(prefix="pdfstudio_lo_") as temp:
        profile = Path(temp) / "profile"
        command = [
            binary,
            f"-env:UserInstallation={profile.as_uri()}",
            "--headless",
            "--nologo",
            "--nodefault",
            "--norestore",
            "--convert-to",
            target_ext,
            "--outdir",
            str(output_dir),
            str(source),
        ]
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except (subprocess.TimeoutExpired, OSError):
            return None
        if completed.returncode != 0:
            return None
    produced = output_dir / f"{source.stem}.{target_ext}"
    return produced if produced.is_file() else None


def create_pdf(lines: Iterable[str], target: Path, title: str = "Dokumen", sizes: tuple[float, float] = A4) -> Path:
    style = ParagraphStyle(
        "body",
        fontName=FONT,
        fontSize=10,
        leading=15,
        alignment=TA_LEFT,
        spaceAfter=4,
    )
    doc = SimpleDocTemplate(
        str(target),
        pagesizes=sizes,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=title,
    )
    story = []
    for line in lines:
        text = html.escape(str(line)).replace("\n", "<br/>")
        story.append(Paragraph(text or "&nbsp;", style))
        if not story[-1].text:
            story.append(Spacer(1, 4))
    if not story:
        story.append(Paragraph("Dokumen kosong", style))
    doc.build(story)
    return target


def create_table_pdf(rows: list[list[object]], target: Path, title: str = "Tabel") -> Path:
    doc = SimpleDocTemplate(str(target), pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=title)
    if not rows:
        rows = [["(kosong)"]]
    width = doc.width / max(1, max(len(row) for row in rows))
    body = [[Paragraph(html.escape(str(cell or "")), ParagraphStyle("cell", fontName=FONT, fontSize=8, leading=11)) for cell in row] for row in rows]
    table = Table(body, colWidths=[width] * max(len(row) for row in rows), repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef0fb")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c7cbe0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    doc.build([table])
    return target


def require_libreoffice() -> str:
    binary = find_libreoffice()
    if not binary:
        raise ToolError(
            "LibreOffice belum terpasang di server. Hubungi administrator untuk mengaktifkan konversi Office.",
            "libreoffice_missing",
        )
    return binary
