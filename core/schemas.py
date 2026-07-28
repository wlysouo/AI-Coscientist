from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class Paper(BaseModel):
    paper_id: str
    title: str
    abstract: str = ""
    year: Optional[int] = None
    citation_count: Optional[int] = None
    url: str = ""


class Hypothesis(BaseModel):
    id: str
    title: str
    mechanism: str
    testable_prediction: str
    citations: list[str] = Field(default_factory=list)
    generation: int = 0
    elo_score: float = 1000.0


class Review(BaseModel):
    hypothesis_id: str
    novelty: float
    plausibility: float
    testability: float
    comments: str
    suggestions: str = ""


class RankingResult(BaseModel):
    winner_id: str
    loser_id: str
    reason: str


class ResearchProposal(BaseModel):
    goal: str
    executive_summary: str
    top_hypotheses: list[Hypothesis]
    suggested_experiments: list[str]
    expected_outcomes: str = ""
    limitations_and_risks: str = ""
    literature_sources: list[Paper] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)


class PipelineStep(BaseModel):
    name: str
    status: str
    detail: dict = Field(default_factory=dict)
