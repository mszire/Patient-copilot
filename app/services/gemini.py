from __future__ import annotations

import json
import logging
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from app.config import Settings

try:
    from google import genai
except Exception:  # pragma: no cover
    genai = None

T = TypeVar("T", bound=BaseModel)


class GeminiService:
    def __init__(self, settings: Settings, logger: logging.Logger | None = None):
        self.settings = settings
        self.logger = logger or logging.getLogger(__name__)
        self.enabled = bool(settings.gemini_api_key and genai is not None)
        if self.enabled:
            self.client = genai.Client(api_key=settings.gemini_api_key)
        else:
            self.client = None

    def generate_structured(self, prompt: str, schema_model: type[T], fallback_payload: dict[str, Any], retries: int = 2) -> T:
        if not self.enabled or self.client is None:
            return schema_model.model_validate(fallback_payload)

        last_error: Exception | None = None
        for _ in range(retries + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                )
                text = self._extract_text(response)
                payload = json.loads(text)
                return schema_model.model_validate(payload)
            except (json.JSONDecodeError, ValidationError, ValueError) as exc:
                last_error = exc
                self.logger.warning("gemini_parse_retry", extra={"extra": {"error": str(exc)}})

        raise ValueError(f"Gemini returned malformed structured output: {last_error}") from last_error

    @staticmethod
    def _extract_text(response: Any) -> str:
        text = getattr(response, "text", None)
        if isinstance(text, str) and text.strip():
            return text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        raise ValueError("Gemini response did not contain text output")
