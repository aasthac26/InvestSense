import json
import os
from typing import Any, Dict, Optional
from groq import Groq
from core.config import GROQ_API_KEY, LLM_MODEL


class LLMClient:
    def __init__(self, model: str = None, api_key: Optional[str] = None):
        self.model = model or LLM_MODEL
        self.client = Groq(api_key=api_key or GROQ_API_KEY)

    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content

    def complete_json(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> Dict[str, Any]:
        strict_system = (
            system_prompt
            + "\n\nRespond with ONLY a valid JSON object. No preamble, "
            "no markdown code fences, no explanation before or after."
        )
        raw = self.complete(strict_system, user_prompt, max_tokens=max_tokens)
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ValueError(f"LLM did not return valid JSON: {e}\nRaw output: {raw[:300]}")