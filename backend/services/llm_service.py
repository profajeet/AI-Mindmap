import functools

import litellm

from backend.settings import settings


class LLMService:
    def __init__(self, s):
        self.model = s.LLM_MODEL
        self.api_base = s.api_base

    async def generate(self, prompt: str) -> str:
        response = await litellm.acompletion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            api_base=self.api_base,
            temperature=0.2,
            max_tokens=1500,
        )
        return response.choices[0].message.content

    async def health_check(self) -> bool:
        try:
            await litellm.acompletion(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                api_base=self.api_base,
                max_tokens=5,
            )
            return True
        except Exception:
            return False

    @property
    def provider(self) -> str:
        return self.model.split("/")[0] if "/" in self.model else self.model

    @property
    def model_name(self) -> str:
        return self.model.split("/", 1)[1] if "/" in self.model else self.model


@functools.lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    return LLMService(settings)
