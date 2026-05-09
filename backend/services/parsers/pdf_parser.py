import io

import pdfplumber

MAX_CHARS = 8000
MAX_PAGES = 20


def _strip_header_footer(lines: list[str]) -> list[str]:
    filtered = []
    for i, line in enumerate(lines):
        if (i == 0 or i == len(lines) - 1) and len(line) < 60:
            continue
        filtered.append(line)
    return filtered


def parse(content: bytes, filename: str) -> dict:
    sections = []
    all_pages: list[str] = []

    with pdfplumber.open(io.BytesIO(content)) as pdf:
        pages = pdf.pages[:MAX_PAGES]
        for page in pages:
            text = page.extract_text() or ""
            lines = text.splitlines()
            lines = _strip_header_footer(lines)
            all_pages.append("\n".join(lines))

    total_chars = 0
    group: list[str] = []
    group_start = 1

    for i, page_text in enumerate(all_pages):
        group.append(page_text)
        if (i + 1) % 3 == 0 or i == len(all_pages) - 1:
            combined = "\n\n".join(group).strip()
            if combined and total_chars < MAX_CHARS:
                chunk = combined[: MAX_CHARS - total_chars]
                end_page = i + 1
                sections.append({
                    "heading": f"Pages {group_start}–{end_page}",
                    "text": chunk,
                })
                total_chars += len(chunk)
            group = []
            group_start = i + 2

    title = filename.rsplit(".", 1)[0] if "." in filename else filename
    return {"source_type": "pdf", "title": title, "sections": sections}
