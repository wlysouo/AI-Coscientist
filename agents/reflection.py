from __future__ import annotations

from agents.base import BaseAgent, load_prompt
from core.schemas import Hypothesis, Review


class ReflectionAgent(BaseAgent):
    name = "reflection"

    def run(self, hypothesis: Hypothesis, literature_context: str) -> Review:
        system_prompt = load_prompt("reflection")
        user_prompt = (
            f"Hypothesis:\n"
            f"ID: {hypothesis.id}\n"
            f"Title: {hypothesis.title}\n"
            f"Mechanism: {hypothesis.mechanism}\n"
            f"Testable prediction: {hypothesis.testable_prediction}\n"
            f"Citations: {', '.join(hypothesis.citations)}\n\n"
            f"Literature context:\n{literature_context}\n\n"
            "Review this hypothesis. Reply in English only."
        )
        data = self.llm.chat_json(system_prompt, user_prompt, temperature=0.3)
        return Review(
            hypothesis_id=data.get("hypothesis_id", hypothesis.id),
            novelty=float(data["novelty"]),
            plausibility=float(data["plausibility"]),
            testability=float(data["testability"]),
            comments=data.get("comments", ""),
            suggestions=data.get("suggestions", ""),
        )
