import io

from docx import Document

MAX_CHARS = 8000


def _table_to_text(table) -> str:
    rows = []
    for row in table.rows:
        rows.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(rows)


def parse(content: bytes, filename: str) -> dict:
    doc = Document(io.BytesIO(content))

    sections: list[dict] = []
    current_heading = "Introduction"
    current_text: list[str] = []
    total_chars = 0

    def flush():
        nonlocal current_heading, current_text
        text = "\n".join(current_text).strip()
        if text:
            sections.append({"heading": current_heading, "text": text})
        current_text = []

    for block in doc.element.body:
        tag = block.tag.split("}")[-1] if "}" in block.tag else block.tag

        if tag == "p":
            from docx.oxml.ns import qn
            style = block.get(qn("w:styleId"), "")
            text = "".join(n.text or "" for n in block.iter() if n.tag.endswith("}t"))
            if not text.strip():
                continue
            if "Heading" in style or style.startswith("h"):
                flush()
                current_heading = text.strip()
            else:
                if total_chars < MAX_CHARS:
                    current_text.append(text.strip())
                    total_chars += len(text)

        elif tag == "tbl":
            from docx.table import Table as DocxTable
            tbl_obj = DocxTable(block, doc)
            tbl_text = _table_to_text(tbl_obj)
            if total_chars < MAX_CHARS:
                current_text.append(tbl_text)
                total_chars += len(tbl_text)

    flush()

    title = filename.rsplit(".", 1)[0] if "." in filename else filename
    return {"source_type": "docx", "title": title, "sections": sections}
