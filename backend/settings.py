from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    LLM_MODEL: str = "anthropic/claude-opus-4-5"
    LLM_API_BASE: str = ""
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    MAX_FILE_SIZE_MB: int = 20
    MAX_TEXT_CHARS: int = 50000
    CORS_ORIGIN: str = "http://localhost:5173"

    @property
    def api_base(self) -> str | None:
        return self.LLM_API_BASE or None

    model_config = {
        "env_file": ".env",
        "extra": "ignore",
        "populate_by_name": True,
    }


settings = Settings()
