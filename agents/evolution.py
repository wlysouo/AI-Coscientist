from __future__ import annotations

from agents.base import BaseAgent, load_prompt
from core.schemas import Hypothesis, Review


class EvolutionAgent(BaseAgent):
    name = "evolution"

    def run(
        self,
        top_hypotheses: list[Hypothesis],
        reviews: list[Review],
        next_generation: int,
    ) -> list[Hypothesis]:
        review_map = {review.hypothesis_id: review for review in reviews}
        blocks: list[str] = []
        for hypothesis in top_hypotheses:
            review = review_map.get(hypothesis.id)
            review_text = ""
            if review:
                review_text = (
                    f"Review: novelty={review.novelty}, plausibility={review.plausibility}, "
                    f"testability={review.testability}\n"
                    f"Comments: {review.comments}\n"
                    f"Suggestions: {review.suggestions}"
                )
            blocks.append(
                f"ID: {hypothesis.id}\n"
                f"Title: {hypothesis.title}\n"
                f"Mechanism: {hypothesis.mechanism}\n"
                f"Prediction: {hypothesis.testable_prediction}\n"
                f"{review_text}"
            )

        system_prompt = load_prompt("evolution")
        user_prompt = (
            "Improve the following top hypotheses. Reply in English only:\n\n"
            + "\n\n---\n\n".join(blocks)
        )
        data = self.llm.chat_json(system_prompt, user_prompt)

        evolved: list[Hypothesis] = []
        for item in data.get("hypotheses", []):
            evolved.append(
                Hypothesis(
                    id=item["id"],
                    title=item["title"],
                    mechanism=item["mechanism"],
                    testable_prediction=item["testable_prediction"],
                    citations=item.get("citations", []),
                    generation=next_generation,
                )
            )
        return evolved
