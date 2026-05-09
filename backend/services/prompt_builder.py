from backend.models.schemas import ParsedContent

MAX_CONTENT_CHARS = 5500

_SYSTEM_INSTRUCTIONS = (
    "You are an expert at extracting structured insights from documents. "
    "Return ONLY valid JSON with no markdown fences, no explanation, and no extra text."
)

_JSON_SCHEMA = """{
  "rootLabel": "Short title (max 4 words)",
  "topics": [
    {
      "title": "Topic name (max 4 words)",
      "points": [
        {
          "point": "Key insight (max 5 words)",
          "details": ["optional detail", "optional detail"]
        }
      ]
    }
  ]
}"""

_PROMPT_TEMPLATE = """{system}

Analyze the following {source_type} document titled "{title}" and extract 4–7 main topics.
For each topic provide 2–5 key points, and 0–2 optional short details per point.

Content:
{content}

Requirements:
- rootLabel: max 4 words summarising the entire document
- topics: 4–7 items, each title max 4 words
- points: 2–5 per topic, each max 5 words
- details: 0–2 per point, each a short phrase

Return ONLY this JSON structure, nothing else:
{schema}"""


def build_mindmap_prompt(content: ParsedContent) -> str:
    section_texts = []
    total = 0
    for section in content.sections:
        block = f"## {section.heading}\n{section.text}"
        if total + len(block) > MAX_CONTENT_CHARS:
            remaining = MAX_CONTENT_CHARS - total
            if remaining > 100:
                section_texts.append(block[:remaining])
            break
        section_texts.append(block)
        total += len(block)

    combined = "\n\n".join(section_texts)

    return _PROMPT_TEMPLATE.format(
        system=_SYSTEM_INSTRUCTIONS,
        source_type=content.source_type,
        title=content.title,
        content=combined,
        schema=_JSON_SCHEMA,
    )
