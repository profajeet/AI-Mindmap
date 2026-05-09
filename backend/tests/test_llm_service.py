import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.services.llm_service import LLMService
from backend.settings import Settings


@pytest.fixture
def mock_settings():
    s = Settings()
    s.LLM_MODEL = "anthropic/claude-opus-4-5"
    s.LLM_API_BASE = ""
    return s


@pytest.fixture
def service(mock_settings):
    return LLMService(mock_settings)


def test_provider_property(service):
    assert service.provider == "anthropic"


def test_model_name_property(service):
    assert service.model_name == "claude-opus-4-5"


def test_provider_no_slash():
    s = Settings()
    s.LLM_MODEL = "ollama"
    svc = LLMService(s)
    assert svc.provider == "ollama"
    assert svc.model_name == "ollama"


@pytest.mark.asyncio
async def test_generate_returns_text(service):
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Hello from LLM"

    with patch("litellm.acompletion", new=AsyncMock(return_value=mock_response)):
        result = await service.generate("test prompt")

    assert result == "Hello from LLM"


@pytest.mark.asyncio
async def test_health_check_true(service):
    mock_response = MagicMock()
    with patch("litellm.acompletion", new=AsyncMock(return_value=mock_response)):
        result = await service.health_check()
    assert result is True


@pytest.mark.asyncio
async def test_health_check_false(service):
    with patch("litellm.acompletion", new=AsyncMock(side_effect=Exception("unreachable"))):
        result = await service.health_check()
    assert result is False
