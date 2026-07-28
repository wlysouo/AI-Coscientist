from __future__ import annotations

import json
import re
from typing import Callable, Iterator, Optional

from agents.base import load_prompt
from agents.evolution import EvolutionAgent
from agents.generation import GenerationAgent
from agents.ranking import RankingAgent
from agents.reflection import ReflectionAgent
from core.schemas import Hypothesis, Paper, PipelineStep, ResearchProposal, Review
from tools.literature import format_literature_context, search_literature
from tools.llm_client import get_llm_client

_LEADING_ENUM_RE = re.compile(r"^\s*(?:\d+[\.\)、:]\s*)+")


class Supervisor:
    def __init__(self) -> None:
        self.generation_agent = GenerationAgent()
        self.reflection_agent = ReflectionAgent()
        self.ranking_agent = RankingAgent()
        self.evolution_agent = EvolutionAgent()
        self.llm = get_llm_client()

    def synthesize_proposal(
        self,
        research_goal: str,
        hypotheses: list[Hypothesis],
        reviews: list[Review],
        papers: list[Paper],
    ) -> ResearchProposal:
        review_map = {review.hypothesis_id: review for review in reviews}
        hypothesis_blocks = []
        for hypothesis in hypotheses:
            review = review_map.get(hypothesis.id)
            review_text = ""
            if review:
                review_text = (
                    f"Scores: novelty={review.novelty}, plausibility={review.plausibility}, "
                    f"testability={review.testability}; comments={review.comments}"
                )
            hypothesis_blocks.append(
                f"{hypothesis.id}: {hypothesis.title}\n"
                f"Mechanism: {hypothesis.mechanism}\n"
                f"Prediction: {hypothesis.testable_prediction}\n"
                f"{review_text}"
            )

        system_prompt = load_prompt("proposal")
        user_prompt = (
            f"Research goal: {research_goal}\n\n"
            f"Final hypotheses:\n" + "\n\n".join(hypothesis_blocks)
            + "\n\nWrite the proposal in English only. "
            "For suggested_experiments, use plain strings without leading numbers."
        )
        data = self.llm.chat_json(system_prompt, user_prompt, temperature=0.4)

        top_hypothesis_items = data.get("top_hypotheses", [])
        if top_hypothesis_items and isinstance(top_hypothesis_items[0], dict):
            if "summary" in top_hypothesis_items[0]:
                for index, item in enumerate(top_hypothesis_items):
                    if index < len(hypotheses):
                        hypotheses[index].title = item.get("title", hypotheses[index].title)

        return ResearchProposal(
            goal=research_goal,
            executive_summary=self._as_text(data.get("executive_summary", "")),
            top_hypotheses=hypotheses,
            suggested_experiments=self._as_string_list(data.get("suggested_experiments", [])),
            expected_outcomes=self._as_text(data.get("expected_outcomes", "")),
            limitations_and_risks=self._as_text(data.get("limitations_and_risks", "")),
            literature_sources=papers,
        )

    @staticmethod
    def _strip_leading_enum(text: str) -> str:
        """Remove leading list markers like '1.', '1)', '1、' so UI can number once."""
        cleaned = text.strip()
        while True:
            updated = _LEADING_ENUM_RE.sub("", cleaned, count=1).strip()
            if updated == cleaned:
                return cleaned
            cleaned = updated

    @staticmethod
    def _as_text(value) -> str:
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            parts = [Supervisor._as_text(item) for item in value]
            return "\n".join(part for part in parts if part)
        if isinstance(value, dict):
            if "description" in value:
                return str(value.get("description", "")).strip()
            if "text" in value:
                return str(value.get("text", "")).strip()
            if "experiment" in value:
                return str(value.get("experiment", "")).strip()
            return json.dumps(value, ensure_ascii=False)
        return str(value)

    @staticmethod
    def _as_string_list(value) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            items = [value]
        elif isinstance(value, list):
            items = [Supervisor._as_text(item) for item in value if item is not None]
        else:
            items = [Supervisor._as_text(value)]
        return [
            Supervisor._strip_leading_enum(item)
            for item in items
            if item and str(item).strip()
        ]

    def run_pipeline(
        self,
        research_goal: str,
        max_iterations: int = 2,
        cache_key: str | None = None,
        offline: bool = False,
        use_literature: bool = True,
        use_reflection: bool = True,
        use_ranking: bool = True,
        use_evolution: bool = True,
        on_step: Optional[Callable[[PipelineStep], None]] = None,
    ) -> tuple[ResearchProposal, list[PipelineStep]]:
        steps: list[PipelineStep] = []

        def emit(name: str, status: str, detail: dict | None = None) -> None:
            step = PipelineStep(name=name, status=status, detail=detail or {})
            steps.append(step)
            if on_step:
                on_step(step)

        papers: list[Paper] = []
        literature_context = "(Literature search disabled.)"

        if use_literature:
            emit("literature_search", "running", {"query": research_goal})
            papers = search_literature(
                research_goal,
                cache_key=cache_key,
                offline=offline,
            )
            literature_context = format_literature_context(papers)
            emit(
                "literature_search",
                "completed",
                {"count": len(papers), "papers": [paper.model_dump() for paper in papers]},
            )
        else:
            emit("literature_search", "skipped")

        emit("generation", "running")
        hypotheses = self.generation_agent.run(
            research_goal,
            literature_context,
            generation=0,
        )
        emit(
            "generation",
            "completed",
            {"hypotheses": [item.model_dump() for item in hypotheses]},
        )

        all_reviews: list[Review] = []

        for iteration in range(max_iterations):
            reviews: list[Review] = []
            if use_reflection:
                emit(f"reflection_round_{iteration + 1}", "running")
                for hypothesis in hypotheses:
                    review = self.reflection_agent.run(hypothesis, literature_context)
                    reviews.append(review)
                all_reviews.extend(reviews)
                emit(
                    f"reflection_round_{iteration + 1}",
                    "completed",
                    {"reviews": [item.model_dump() for item in reviews]},
                )
            else:
                emit(f"reflection_round_{iteration + 1}", "skipped")
                reviews = [
                    Review(
                        hypothesis_id=h.id,
                        novelty=3.0,
                        plausibility=3.0,
                        testability=3.0,
                        comments="Reflection disabled",
                    )
                    for h in hypotheses
                ]
                all_reviews.extend(reviews)

            debate_results = []
            if use_ranking:
                emit(f"ranking_round_{iteration + 1}", "running")
                top_hypotheses, debate_results = self.ranking_agent.run(hypotheses, reviews)
                emit(
                    f"ranking_round_{iteration + 1}",
                    "completed",
                    {
                        "top_hypotheses": [item.model_dump() for item in top_hypotheses],
                        "debates": [item.model_dump() for item in debate_results],
                    },
                )
            else:
                emit(f"ranking_round_{iteration + 1}", "skipped")
                top_hypotheses = hypotheses[:2]

            is_last_iteration = iteration >= max_iterations - 1
            if is_last_iteration or not use_evolution:
                hypotheses = top_hypotheses
                if not use_evolution:
                    emit(f"evolution_round_{iteration + 1}", "skipped")
                break

            emit(f"evolution_round_{iteration + 1}", "running")
            hypotheses = self.evolution_agent.run(
                top_hypotheses,
                reviews,
                next_generation=iteration + 1,
            )
            emit(
                f"evolution_round_{iteration + 1}",
                "completed",
                {"hypotheses": [item.model_dump() for item in hypotheses]},
            )

        emit("proposal", "running")
        proposal = self.synthesize_proposal(
            research_goal,
            hypotheses,
            all_reviews,
            papers,
        )
        emit(
            "proposal",
            "completed",
            {"proposal": proposal.model_dump(mode="json")},
        )
        return proposal, steps

    def run_pipeline_stream(
        self,
        research_goal: str,
        **kwargs,
    ) -> Iterator[PipelineStep]:
        collected: list[PipelineStep] = []

        def on_step(step: PipelineStep) -> None:
            collected.append(step)

        proposal, steps = self.run_pipeline(research_goal, on_step=on_step, **kwargs)
        yield from steps
        yield PipelineStep(
            name="final_proposal",
            status="completed",
            detail={"proposal": proposal.model_dump(mode="json")},
        )
