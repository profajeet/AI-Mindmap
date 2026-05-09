import json
import re
from datetime import datetime, timezone

from fastapi import APIRouter
from fastapi.responses import Response

from backend.models.schemas import MindMapSession

router = APIRouter()


def _safe_filename(label: str) -> str:
    return re.sub(r"[^\w\-]", "_", label)


@router.post("/export")
async def export_session(session: MindMapSession):
    session.updatedAt = datetime.now(timezone.utc).isoformat()
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    safe_label = _safe_filename(session.mapData.rootLabel)
    filename = f"{safe_label}-{date_str}.mindmap"

    content = json.dumps(session.model_dump(), indent=2, ensure_ascii=False)

    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
