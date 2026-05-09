import io
import json
import os

import pytest
from fpdf import FPDF
from docx import Document
from docx.shared import Pt
import pandas as pd
from openpyxl import Workbook

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def _make_xlsx() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Sales"
    headers = ["Date", "Product", "Region", "Revenue", "Units"]
    ws.append(headers)
    import random, datetime
    random.seed(42)
    products = ["Widget A", "Widget B", "Gadget X"]
    regions = ["North", "South", "East", "West"]
    base = datetime.date(2024, 1, 1)
    for i in range(20):
        row = [
            (base + datetime.timedelta(days=i * 5)).isoformat(),
            random.choice(products),
            random.choice(regions),
            round(random.uniform(500, 5000), 2),
            random.randint(10, 200),
        ]
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _make_docx() -> bytes:
    doc = Document()
    for section_num in range(1, 4):
        doc.add_heading(f"Chapter {section_num}", level=1)
        doc.add_paragraph(f"This is the first paragraph of chapter {section_num}.")
        doc.add_paragraph(f"This is the second paragraph of chapter {section_num}.")
        table = doc.add_table(rows=3, cols=3)
        for r in range(3):
            for c in range(3):
                table.cell(r, c).text = f"R{r}C{c}"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _make_pdf() -> bytes:
    pdf = FPDF()
    pdf.set_margins(10, 10, 10)
    for page_num in range(1, 4):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(190, 10, f"Page {page_num} Title", ln=True)
        pdf.set_font("Helvetica", size=11)
        for para in range(3):
            sentence = f"Paragraph {para + 1} on page {page_num}. This is sample text. "
            pdf.multi_cell(190, 8, sentence * 3)
            pdf.ln(2)
    return pdf.output()


def _make_mindmap() -> bytes:
    session = {
        "version": "1.0",
        "createdAt": "2025-05-09T14:32:00Z",
        "updatedAt": "2025-05-09T14:45:00Z",
        "sourceInfo": {
            "filename": "sales_report.xlsx",
            "source_type": "xlsx",
            "char_count": 3421,
        },
        "provider": "anthropic",
        "model": "claude-opus-4-5",
        "mapData": {
            "rootLabel": "Sales Report 2024",
            "topics": [
                {
                    "title": "Revenue Trends",
                    "color": "#7C6AF7",
                    "points": [
                        {"point": "Q4 peaked at 2.1M", "details": ["Dec highest month"]}
                    ],
                }
            ],
        },
        "nodeStates": [
            {"id": "node-0", "collapsed": False, "x": 0, "y": 0},
            {"id": "node-1", "collapsed": True, "x": 220, "y": -80},
        ],
    }
    return json.dumps(session).encode()


@pytest.fixture(scope="session", autouse=True)
def create_fixtures():
    os.makedirs(FIXTURES_DIR, exist_ok=True)
    with open(os.path.join(FIXTURES_DIR, "sample.xlsx"), "wb") as f:
        f.write(_make_xlsx())
    with open(os.path.join(FIXTURES_DIR, "sample.docx"), "wb") as f:
        f.write(_make_docx())
    with open(os.path.join(FIXTURES_DIR, "sample.pdf"), "wb") as f:
        f.write(_make_pdf())
    with open(os.path.join(FIXTURES_DIR, "sample.mindmap"), "wb") as f:
        f.write(_make_mindmap())


@pytest.fixture
def fixtures_dir():
    return FIXTURES_DIR
