from fastapi import APIRouter, Depends

from backend.models.schemas import HealthResponse
from backend.services.llm_service import LLMService, get_llm_service

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(llm: LLMService = Depends(get_llm_service)):
    return HealthResponse(
        status="ok",
        llm_model=llm.model,
        llm_api_base=llm.api_base or "",
        llm_reachable=await llm.health_check(),
    )
