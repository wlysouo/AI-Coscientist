from __future__ import annotations

import itertools

from agents.base import BaseAgent, load_prompt
from core.schemas import Hypothesis, RankingResult, Review


class RankingAgent(BaseAgent):
    name = "ranking"

    def weighted_score(self, review: Review) -> float:
        return (
            0.3 * review.novelty
            + 0.4 * review.plausibility
            + 0.3 * review.testability
        )

    def run(
        self,
        hypotheses: list[Hypothesis],
        reviews: list[Review],
    ) -> tuple[list[Hypothesis], list[RankingResult]]:
        review_map = {review.hypothesis_id: review for review in reviews}
        scored = [
            (hypothesis, self.weighted_score(review_map[hypothesis.id]))
            for hypothesis in hypotheses
            if hypothesis.id in review_map
        ]
        scored.sort(key=lambda item: item[1], reverse=True)

        top_candidates = [item[0] for item in scored[: min(4, len(scored))]]
        if len(top_candidates) <= 2:
            return top_candidates, []

        wins = {hypothesis.id: 0 for hypothesis in top_candidates}
        debate_results: list[RankingResult] = []
        system_prompt = load_prompt("ranking")

        for left, right in itertools.combinations(top_candidates, 2):
            user_prompt = (
                f"Hypothesis A:\n"
                f"ID: {left.id}\n"
                f"Title: {left.title}\n"
                f"Mechanism: {left.mechanism}\n"
                f"Prediction: {left.testable_prediction}\n\n"
                f"Hypothesis B:\n"
                f"ID: {right.id}\n"
                f"Title: {right.title}\n"
                f"Mechanism: {right.mechanism}\n"
                f"Prediction: {right.testable_prediction}\n\n"
                "Select the stronger hypothesis. Explain in English only."
            )
            data = self.llm.chat_json(system_prompt, user_prompt, temperature=0.2)
            result = RankingResult(
                winner_id=data["winner_id"],
                loser_id=data["loser_id"],
                reason=data.get("reason", ""),
            )
            debate_results.append(result)
            if result.winner_id in wins:
                wins[result.winner_id] += 1

        ranked = sorted(top_candidates, key=lambda h: wins[h.id], reverse=True)
        return ranked[:2], debate_results
