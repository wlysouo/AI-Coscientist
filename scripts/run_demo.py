"""Run one offline-backed demo pipeline and print results."""
from __future__ import annotations

import json
from pathlib import Path

from core.supervisor import Supervisor
from db.database import init_db, save_project_result
from tools.literature import load_demo_cases


def main() -> None:
    cases = load_demo_cases()
    case = cases[0]
    print("=" * 60)
    print(f"Demo: {case['title']}")
    print(f"Goal: {case['research_goal']}")
    print("=" * 60)

    supervisor = Supervisor()
    session_factory = init_db()

    proposal, steps = supervisor.run_pipeline(
        research_goal=case["research_goal"],
        max_iterations=2,
        cache_key=case["id"],
        offline=True,
        use_literature=True,
        use_reflection=True,
        use_ranking=True,
        use_evolution=True,
        on_step=lambda step: print(f"[{step.status}] {step.name}"),
    )

    project_id = "demo_run_001"
    save_project_result(
        session_factory,
        project_id,
        case["research_goal"],
        proposal.model_dump(mode="json"),
    )

    out_path = Path("data") / "last_demo_result.json"
    out_path.write_text(
        json.dumps(proposal.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("EXECUTIVE SUMMARY")
    print("=" * 60)
    print(proposal.executive_summary)
    print("\nTOP HYPOTHESES")
    for h in proposal.top_hypotheses:
        print(f"- [{h.id}] {h.title}")
        print(f"  mechanism: {h.mechanism[:160]}...")
    print("\nSUGGESTED EXPERIMENTS")
    for i, exp in enumerate(proposal.suggested_experiments, 1):
        print(f"{i}. {exp}")
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
