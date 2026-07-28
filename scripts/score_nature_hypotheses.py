"""Score and rank the Nature-today hypotheses with Reflection + Ranking agents."""
from __future__ import annotations

import json
from pathlib import Path

from agents.ranking import RankingAgent
from agents.reflection import ReflectionAgent
from core.schemas import Hypothesis
from tools.literature import format_literature_context
from core.schemas import Paper


def load_inputs():
    papers_raw = json.loads(Path("data/nature_today_2026-07-25.json").read_text(encoding="utf-8"))
    hyp_raw = json.loads(Path("data/nature_today_hypotheses.json").read_text(encoding="utf-8"))

    papers = [
        Paper(
            paper_id=item["doi"],
            title=item["title"],
            abstract=item.get("abstract") or "",
            year=2026,
            url=item.get("url") or f"https://doi.org/{item['doi']}",
        )
        for item in papers_raw
    ]
    literature_context = format_literature_context(papers)

    hypotheses = []
    for item in hyp_raw["hypotheses"]:
        hypotheses.append(
            Hypothesis(
                id=item["id"],
                title=item["title"],
                mechanism=item["mechanism"],
                testable_prediction=item["testable_prediction"],
                citations=item.get("citations", []),
                generation=0,
            )
        )
    return hypotheses, literature_context, hyp_raw


def main() -> None:
    hypotheses, literature_context, hyp_raw = load_inputs()
    reflection = ReflectionAgent()
    ranking = RankingAgent()

    print("=" * 60)
    print("Reflection scoring")
    print("=" * 60)

    reviews = []
    for h in hypotheses:
        print(f"[running] reflection {h.id}")
        review = reflection.run(h, literature_context)
        reviews.append(review)
        score = 0.3 * review.novelty + 0.4 * review.plausibility + 0.3 * review.testability
        print(
            f"[{h.id}] novelty={review.novelty:.1f} "
            f"plausibility={review.plausibility:.1f} "
            f"testability={review.testability:.1f} "
            f"weighted={score:.2f}"
        )
        print(f"  comments: {review.comments[:160]}...")

    print("\n" + "=" * 60)
    print("Ranking tournament")
    print("=" * 60)
    top2, debates = ranking.run(hypotheses, reviews)
    print("Top-2:")
    for h in top2:
        print(f"- {h.id}: {h.title}")

    print("\nPairwise debates:")
    for d in debates:
        print(f"- {d.winner_id} > {d.loser_id}: {d.reason[:140]}...")

    # Build ranked table by weighted score then debate wins
    review_map = {r.hypothesis_id: r for r in reviews}
    weighted = {
        h.id: 0.3 * review_map[h.id].novelty
        + 0.4 * review_map[h.id].plausibility
        + 0.3 * review_map[h.id].testability
        for h in hypotheses
    }
    wins = {h.id: 0 for h in hypotheses}
    for d in debates:
        if d.winner_id in wins:
            wins[d.winner_id] += 1

    ranked = sorted(hypotheses, key=lambda h: (wins[h.id], weighted[h.id]), reverse=True)

    result = {
        "query_date": hyp_raw.get("query_date"),
        "scoring_model": "deepseek-v4-flash",
        "reviews": [r.model_dump() for r in reviews],
        "debates": [d.model_dump() for d in debates],
        "weighted_scores": weighted,
        "debate_wins": wins,
        "ranked_hypotheses": [
            {
                "rank": i + 1,
                "id": h.id,
                "title": h.title,
                "weighted_score": round(weighted[h.id], 3),
                "debate_wins": wins[h.id],
                "novelty": review_map[h.id].novelty,
                "plausibility": review_map[h.id].plausibility,
                "testability": review_map[h.id].testability,
                "comments": review_map[h.id].comments,
                "suggestions": review_map[h.id].suggestions,
            }
            for i, h in enumerate(ranked)
        ],
        "top2": [h.model_dump() for h in top2],
    }

    out = Path("data/nature_today_hypothesis_scores.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved: {out}")
    print("\nFinal ranking:")
    for item in result["ranked_hypotheses"]:
        print(
            f"#{item['rank']} {item['id']}  "
            f"weighted={item['weighted_score']}  wins={item['debate_wins']}  "
            f"{item['title']}"
        )


if __name__ == "__main__":
    main()
