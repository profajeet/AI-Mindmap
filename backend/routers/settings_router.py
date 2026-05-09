from fastapi import APIRouter, Depends

from backend.models.schemas import HealthResponse, ProviderUpdateRequest
from backend.services.llm_service import LLMService, get_llm_service
from backend.settings import settings

router = APIRouter()


@router.put("/settings", response_model=HealthResponse)
async def update_settings(
    body: ProviderUpdateRequest,
    llm: LLMService = Depends(get_llm_service),
):
    settings.LLM_MODEL = body.llm_model
    settings.LLM_API_BASE = body.llm_api_base
    get_llm_service.cache_clear()

    new_llm = get_llm_service()
    return HealthResponse(
        status="ok",
        llm_model=new_llm.model,
        llm_api_base=new_llm.api_base or "",
        llm_reachable=await new_llm.health_check(),
    )
