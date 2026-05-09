import json
import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from backend.models.schemas import MindMapResponse, SourceInfo, Topic
from backend.services.llm_service import LLMService, get_llm_service
from backend.services.parser import EmptyContentError, UnsupportedFileTypeError, extract_content
from backend.services.prompt_builder import build_mindmap_prompt
from backend.settings import settings

router = APIRouter()

TOPIC_COLORS = ["#7C6AF7", "#F7846A", "#6AF7C4", "#F7D06A", "#6AAFF7", "#F76AB4"]


def _strip_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _assign_colors(topics: list[dict]) -> list[Topic]:
    result = []
    for i, t in enumerate(topics):
        color = TOPIC_COLORS[i % len(TOPIC_COLORS)]
        result.append(Topic(title=t["title"], color=color, points=t.get("points", [])))
    return result


@router.post("/upload", response_model=MindMapResponse)
async def upload(
    file: UploadFile | None = File(None),
    text_input: str | None = Form(None),
    llm: LLMService = Depends(get_llm_service),
):
    if file is not None and text_input is not None:
        raise HTTPException(400, "Provide a file or text, not both.")
    if file is None and text_input is None:
        raise HTTPException(400, "No input provided.")

    file_bytes = None
    filename = None

    if file is not None:
        file_bytes = await file.read()
        filename = file.filename or "upload"
        max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if len(file_bytes) > max_bytes:
            raise HTTPException(413, f"File too large. Max {settings.MAX_FILE_SIZE_MB}MB allowed.")

    if text_input is not None and len(text_input) > settings.MAX_TEXT_CHARS:
        raise HTTPException(400, f"Text too long. Max {settings.MAX_TEXT_CHARS} characters.")

    try:
        parsed = extract_content(file_bytes, filename, text_input)
    except UnsupportedFileTypeError as e:
        raise HTTPException(400, str(e))
    except EmptyContentError:
        raise HTTPException(400, "No content found in input.")

    char_count = sum(len(s.text) for s in parsed.sections)
    prompt = build_mindmap_prompt(parsed)

    raw_response = await llm.generate(prompt)
    try:
        data = json.loads(_strip_fences(raw_response))
    except json.JSONDecodeError:
        raw_response = await llm.generate(prompt)
        try:
            data = json.loads(_strip_fences(raw_response))
        except json.JSONDecodeError:
            raise HTTPException(422, "AI returned unreadable response.")

    topics = _assign_colors(data.get("topics", []))

    return MindMapResponse(
        rootLabel=data.get("rootLabel", parsed.title),
        sourceInfo=SourceInfo(
            filename=filename or "text_input",
            source_type=parsed.source_type,
            char_count=char_count,
        ),
        topics=topics,
        generatedAt=datetime.now(timezone.utc).isoformat(),
        provider=llm.provider,
        model=llm.model_name,
    )
