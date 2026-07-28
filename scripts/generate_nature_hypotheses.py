"""Generate 5 experimental hypotheses from today's Nature biomedical papers."""
from __future__ import annotations

import json
from pathlib import Path

from agents.base import load_prompt
from tools.llm_client import get_llm_client


SYSTEM = """你是一位生物医学实验设计专家。请严格依据提供的 Nature 系列今日论文摘要，提出 5 条全新、可检验的科学假设，用于指导后续实验。

硬性要求：
1. 每条假设必须明确引用至少一篇所给论文（给出 DOI 或标题）
2. 假设必须是论文结论的延伸或交叉整合，不能简单复述原文结论
3. 每条包含：id, title, mechanism, testable_prediction, suggested_experiment, citations, source_dois
4. 实验建议需具体（模型、读数指标、对照）
5. 输出严格 JSON，不要 markdown 代码块

输出格式：
{
  "hypotheses": [
    {
      "id": "N1",
      "title": "...",
      "mechanism": "...",
      "testable_prediction": "...",
      "suggested_experiment": "...",
      "citations": ["..."],
      "source_dois": ["10.1038/..."]
    }
  ]
}
"""


def main() -> None:
    papers = json.loads(Path("data/nature_today_2026-07-25.json").read_text(encoding="utf-8"))
    lit_blocks = []
    for i, p in enumerate(papers, 1):
        lit_blocks.append(
            f"[{i}] Journal: {p['journal']}\n"
            f"Title: {p['title']}\n"
            f"DOI: {p['doi']}\n"
            f"Published: {p['published']}\n"
            f"Abstract: {p['abstract'] or '(no abstract in Crossref)'}"
        )
    user = (
        "以下是 2026-07-25 在 Nature 正刊/子刊发布的生物医学相关论文：\n\n"
        + "\n\n".join(lit_blocks)
        + "\n\n请据此提出 5 条新假设以指导实验。"
    )

    llm = get_llm_client()
    data = llm.chat_json(SYSTEM, user, temperature=0.6)
    out = Path("data/nature_today_hypotheses.json")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
