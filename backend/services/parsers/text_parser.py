MAX_SECTION_CHARS = 500
MAX_SECTIONS = 10


def parse(content: str, filename: str, max_chars: int = 50000) -> dict:
    text = content[:max_chars]
    lines = text.splitlines()

    title = "Text Input"
    for line in lines:
        if line.strip():
            title = line.strip()[:80]
            break

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    sections: list[dict] = []
    current_chunk: list[str] = []
    current_len = 0
    section_idx = 1

    for para in paragraphs:
        if current_len + len(para) > MAX_SECTION_CHARS and current_chunk:
            sections.append({
                "heading": f"Section {section_idx}",
                "text": "\n\n".join(current_chunk),
            })
            section_idx += 1
            current_chunk = []
            current_len = 0
            if len(sections) >= MAX_SECTIONS:
                break
        current_chunk.append(para)
        current_len += len(para)

    if current_chunk and len(sections) < MAX_SECTIONS:
        sections.append({
            "heading": f"Section {section_idx}",
            "text": "\n\n".join(current_chunk),
        })

    return {"source_type": "text", "title": title, "sections": sections}
