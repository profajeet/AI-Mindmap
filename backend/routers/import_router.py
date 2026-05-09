import json

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import ValidationError

from backend.models.schemas import MindMapSession

router = APIRouter()

SUPPORTED_VERSION = "1.0"


@router.post("/import", response_model=MindMapSession)
async def import_session(file: UploadFile = File(...)):
    raw = await file.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(422, "Invalid .mindmap file.")

    try:
        session = MindMapSession(**data)
    except (ValidationError, Exception):
        raise HTTPException(422, "Invalid .mindmap file.")

    if session.version != SUPPORTED_VERSION:
        raise HTTPException(400, f"Unsupported .mindmap version: {session.version}.")

    return session
