from __future__ import annotations

from agents.base import BaseAgent, load_prompt
from core.schemas import Hypothesis


class GenerationAgent(BaseAgent):
    name = "generation"

    def run(
        self,
        research_goal: str,
        literature_context: str,
        generation: int = 0,
    ) -> list[Hypothesis]:
        system_prompt = load_prompt("generation")
        user_prompt = (
            f"Research goal:\n{research_goal}\n\n"
            f"Literature abstracts:\n{literature_context}\n\n"
            "Generate 3–5 hypotheses. Reply in English only."
        )
        data = self.llm.chat_json(system_prompt, user_prompt)

        hypotheses: list[Hypothesis] = []
        for item in data.get("hypotheses", []):
            hypotheses.append(
                Hypothesis(
                    id=item["id"],
                    title=item["title"],
                    mechanism=item["mechanism"],
                    testable_prediction=item["testable_prediction"],
                    citations=item.get("citations", []),
                    generation=generation,
                )
            )
        return hypotheses
