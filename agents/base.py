from __future__ import annotations

from typing import Optional

import config
from tools.llm_client import LLMClient, get_llm_client


def load_prompt(name: str) -> str:
    path = config.PROMPTS_DIR / f"{name}.txt"
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


class BaseAgent:
    name: str = "base"

    def __init__(self) -> None:
        self._llm: Optional[LLMClient] = None

    @property
    def llm(self) -> LLMClient:
        if self._llm is None:
            self._llm = get_llm_client()
        return self._llm

    def run(self, *args, **kwargs):
        raise NotImplementedError
