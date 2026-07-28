# AI-Coscientist

An undergraduate multi-agent AI co-scientist built on DeepSeek, following Google Co-Scientist’s **Generate → Debate → Evolve** architecture.

## Features

- **Generation Agent**: produces 3–5 hypotheses from a research goal and literature abstracts
- **Reflection Agent**: virtual peer review (novelty / plausibility / testability)
- **Ranking Agent**: weighted shortlist + LLM pairwise debate → Top-2
- **Evolution Agent**: revises hypotheses from review feedback
- **Supervisor**: orchestrates the pipeline and synthesizes a research proposal
- **Streamlit UI**: visual run timeline, ablation modes, offline demo

## Quick start

```powershell
cd C:\Users\Administrator\Projects\ai-coscientist
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set your DeepSeek API key:

```env
DEEPSEEK_API_KEY=sk-xxxxxxxx
```

Launch the app:

```powershell
streamlit run app.py
```

## APIs

| API | Endpoint | Purpose | Required |
|-----|----------|---------|----------|
| DeepSeek | `https://api.deepseek.com` | LLM reasoning | ✅ |
| Semantic Scholar | `https://api.semanticscholar.org/graph/v1/` | Literature search | Recommended |
| PubMed E-utilities | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/` | Literature fallback | Optional |

### DeepSeek setup

1. Open https://platform.deepseek.com
2. Create an API key
3. Put it in `.env` as `DEEPSEEK_API_KEY`

### Literature APIs (optional)

- **Semantic Scholar key**: https://www.semanticscholar.org/product/api
- **PubMed key**: https://www.ncbi.nlm.nih.gov/account/ → Settings → API Key

## Local assets

```
data/
├── demo_cases.json          # 3 demo research questions
├── ablation_configs.json    # Ablation experiment configs
└── paper_cache/             # Offline literature cache
prompts/                     # Agent prompt templates (English)
```

## Project layout

```
ai-coscientist/
├── app.py                   # Streamlit entry
├── config.py
├── agents/                  # 4 agents
├── core/                    # Supervisor + schemas
├── tools/                   # LLM + literature search
├── db/                      # SQLite persistence
├── prompts/
├── data/
└── tests/
```

## Ablation modes

Choose a mode in the Streamlit sidebar:

- `full_pipeline` — full loop
- `no_literature` — disable literature search
- `no_reflection` — disable virtual review
- `single_agent_baseline` — Generation only

## Tests

```powershell
python -m pytest tests/ -q
```

## Cost note

On DeepSeek, a full demo typically costs a few yuan. Semantic Scholar and PubMed are free.

## References

- [Google Co-Scientist Blog](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
- [DeepSeek API Docs](https://api-docs.deepseek.com/)
