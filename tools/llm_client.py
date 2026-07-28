from __future__ import annotations

import json
from typing import Optional

from openai import OpenAI

import config

# DeepSeek often defaults to Chinese; force English for all agent outputs.
_ENGLISH_ONLY = (
    "Language policy (mandatory): Write ALL natural-language content in English only. "
    "Do not use Chinese characters in any field. JSON keys stay as specified."
)


class LLMClient:
    def __init__(self) -> None:
        if not config.DEEPSEEK_API_KEY:
            raise ValueError(
                "DEEPSEEK_API_KEY is not set. Copy .env.example to .env and add your API key."
            )
        self.client = OpenAI(
            api_key=config.DEEPSEEK_API_KEY,
            base_url=config.LLM_BASE_URL,
        )
        self.model = config.LLM_MODEL
        self.last_tokens_used = 0

    @staticmethod
    def _with_english_policy(system_prompt: str) -> str:
        if "Language policy" in system_prompt:
            return system_prompt
        return f"{_ENGLISH_ONLY}\n\n{system_prompt}"

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = True,
        temperature: float = 0.7,
    ) -> str:
        kwargs: dict = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self._with_english_policy(system_prompt)},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        response = self.client.chat.completions.create(**kwargs)
        usage = response.usage
        if usage:
            self.last_tokens_used = usage.total_tokens or 0
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("LLM returned empty content")
        return content

    def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
    ) -> dict:
        raw = self.chat(system_prompt, user_prompt, json_mode=True, temperature=temperature)
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"LLM returned non-JSON content: {raw[:200]}") from exc


_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
