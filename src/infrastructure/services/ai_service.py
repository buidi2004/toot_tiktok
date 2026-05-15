from __future__ import annotations

import os
from typing import Optional, TYPE_CHECKING

from core.domain.exceptions import InfrastructureException
from core.ports.services import IAIService


class AsyncAIService(IAIService):
    def __init__(self, model: str = "gpt-4o-mini") -> None:
        self.model = model
        self._client: Optional["AsyncOpenAI"] = None

    async def translate_caption(self, text: str) -> str:
        if not text:
            return ""

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return text

        try:
            from openai import AsyncOpenAI
        except Exception:
            return text

        try:
            if self._client is None:
                self._client = AsyncOpenAI(api_key=api_key)
            response = await self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Translate to Vietnamese."},
                    {"role": "user", "content": text},
                ],
            )
            content = response.choices[0].message.content
            return content.strip() if content else ""
        except Exception as exc:
            raise InfrastructureException(
                "AI translation failed",
                {"error": str(exc)},
            ) from exc


if TYPE_CHECKING:
    from openai import AsyncOpenAI
