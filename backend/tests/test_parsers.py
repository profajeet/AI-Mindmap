import os
import pytest

from backend.services.parsers import xlsx_parser, docx_parser, pdf_parser, text_parser


def _check_shape(result: dict):
    assert "source_type" in result
    assert "title" in result
    assert "sections" in result
    assert isinstance(result["sections"], list)
    assert len(result["sections"]) > 0
    for s in result["sections"]:
        assert "heading" in s
        assert "text" in s


def test_xlsx_parser(fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.xlsx")
    with open(path, "rb") as f:
        content = f.read()
    result = xlsx_parser.parse(content, "sample.xlsx")
    _check_shape(result)
    assert result["source_type"] == "xlsx"
    assert result["title"] == "sample"


def test_docx_parser(fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.docx")
    with open(path, "rb") as f:
        content = f.read()
    result = docx_parser.parse(content, "sample.docx")
    _check_shape(result)
    assert result["source_type"] == "docx"


def test_pdf_parser(fixtures_dir):
    path = os.path.join(fixtures_dir, "sample.pdf")
    with open(path, "rb") as f:
        content = f.read()
    result = pdf_parser.parse(content, "sample.pdf")
    _check_shape(result)
    assert result["source_type"] == "pdf"


def test_text_parser():
    text = "My Document Title\n\nFirst paragraph content here.\n\nSecond paragraph content here."
    result = text_parser.parse(text, "text_input")
    _check_shape(result)
    assert result["source_type"] == "text"
    assert result["title"] == "My Document Title"


def test_text_parser_max_chars():
    text = "Title\n\n" + ("A" * 100 + "\n\n") * 200
    result = text_parser.parse(text, "text_input", max_chars=500)
    assert len(result["sections"]) <= 10
