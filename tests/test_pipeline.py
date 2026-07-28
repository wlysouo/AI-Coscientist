from agents.ranking import RankingAgent
from core.schemas import Hypothesis, Review


def test_weighted_score():
    agent = RankingAgent()
    review = Review(
        hypothesis_id="H1",
        novelty=5,
        plausibility=4,
        testability=3,
        comments="test",
    )
    score = agent.weighted_score(review)
    assert score == 0.3 * 5 + 0.4 * 4 + 0.3 * 3


def test_ranking_returns_top_two_without_llm():
    agent = RankingAgent()
    hypotheses = [
        Hypothesis(
            id="H1",
            title="A",
            mechanism="m1",
            testable_prediction="p1",
        ),
        Hypothesis(
            id="H2",
            title="B",
            mechanism="m2",
            testable_prediction="p2",
        ),
    ]
    reviews = [
        Review(
            hypothesis_id="H1",
            novelty=5,
            plausibility=5,
            testability=5,
            comments="",
        ),
        Review(
            hypothesis_id="H2",
            novelty=1,
            plausibility=1,
            testability=1,
            comments="",
        ),
    ]
    top, debates = agent.run(hypotheses, reviews)
    assert len(top) == 2
    assert top[0].id == "H1"
    assert debates == []
