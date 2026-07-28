from __future__ import annotations

import json
import uuid

import streamlit as st

import config
from core.supervisor import Supervisor
from db.database import init_db, save_project_result
from tools.literature import load_demo_cases

STEP_LABELS = {
    "literature_search": "Literature search",
    "generation": "Hypothesis generation",
    "reflection_round_1": "Reflection · Round 1",
    "reflection_round_2": "Reflection · Round 2",
    "reflection_round_3": "Reflection · Round 3",
    "ranking_round_1": "Ranking tournament · Round 1",
    "ranking_round_2": "Ranking tournament · Round 2",
    "ranking_round_3": "Ranking tournament · Round 3",
    "evolution_round_1": "Hypothesis evolution · Round 1",
    "evolution_round_2": "Hypothesis evolution · Round 2",
    "proposal": "Research proposal synthesis",
}


st.set_page_config(page_title="AI-Coscientist", page_icon="🔬", layout="wide")

st.markdown(
    """
    <style>
      html, body, [class*="css"] { font-size: 18px !important; }
      .stApp { font-size: 1.05rem; }
      h1 { font-size: 2.35rem !important; line-height: 1.25 !important; }
      h2, h3 { font-size: 1.55rem !important; line-height: 1.35 !important; }
      p, li, label, .stMarkdown, .stText, .stCaption {
        font-size: 1.08rem !important;
        line-height: 1.65 !important;
      }
      .stCaption, [data-testid="stCaptionContainer"] {
        font-size: 1rem !important;
        opacity: 0.9;
      }
      .stButton > button, .stDownloadButton > button {
        font-size: 1.08rem !important;
        padding: 0.55rem 1.1rem !important;
      }
      .stTextArea textarea, .stTextInput input, .stSelectbox, .stNumberInput input {
        font-size: 1.08rem !important;
        line-height: 1.5 !important;
      }
      .stExpander summary, [data-testid="stExpander"] summary {
        font-size: 1.12rem !important;
      }
      section[data-testid="stSidebar"] {
        font-size: 1.05rem !important;
      }
      section[data-testid="stSidebar"] h1,
      section[data-testid="stSidebar"] h2,
      section[data-testid="stSidebar"] h3 {
        font-size: 1.25rem !important;
      }
      .stTabs [data-baseweb="tab"] {
        font-size: 1.12rem !important;
        padding: 0.6rem 1rem !important;
      }
      .stAlert, [data-testid="stAlert"] {
        font-size: 1.05rem !important;
      }
      div[data-testid="stMarkdownContainer"] p {
        margin-bottom: 0.55rem;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🔬 AI-Coscientist")
st.caption("DeepSeek-powered multi-agent research collaborator · Generate → Debate → Evolve")


def step_label(name: str) -> str:
    return STEP_LABELS.get(name, name)


def render_sidebar() -> dict:
    st.sidebar.header("Run settings")
    demo_cases = load_demo_cases()
    demo_options = {"Custom input": None}
    demo_options.update({case["title"]: case for case in demo_cases})

    selected_demo = st.sidebar.selectbox("Demo case", list(demo_options.keys()))
    demo_case = demo_options[selected_demo]

    offline_mode = st.sidebar.checkbox("Offline mode (use local paper cache)", value=False)
    ablation_mode = st.sidebar.selectbox(
        "Experiment mode",
        ["full_pipeline", "no_literature", "no_reflection", "single_agent_baseline"],
    )

    ablation_path = config.DATA_DIR / "ablation_configs.json"
    ablation_configs = json.loads(ablation_path.read_text(encoding="utf-8"))
    ablation = ablation_configs[ablation_mode]

    return {
        "demo_case": demo_case,
        "offline": offline_mode,
        "ablation": ablation,
        "ablation_mode": ablation_mode,
    }


def ensure_api_key() -> bool:
    if config.DEEPSEEK_API_KEY:
        return True
    st.error(
        "DEEPSEEK_API_KEY not found. Copy `.env.example` to `.env` and add your DeepSeek API key."
    )
    st.code("copy .env.example .env", language="powershell")
    return False


def render_step_detail(name: str, detail: dict) -> None:
    if not detail:
        st.caption("No additional output for this step.")
        return

    if "papers" in detail:
        st.write(f"Retrieved **{detail.get('count', len(detail['papers']))}** papers")
        for paper in detail["papers"]:
            st.markdown(
                f"- **{paper.get('title', 'Untitled')}** "
                f"({paper.get('year') or 'N/A'})  \n"
                f"  { (paper.get('abstract') or '')[:180] }..."
            )
        return

    if "hypotheses" in detail:
        for hyp in detail["hypotheses"]:
            st.markdown(f"**[{hyp.get('id')}] {hyp.get('title')}**")
            st.markdown(f"- Mechanism: {hyp.get('mechanism', '')}")
            st.markdown(f"- Testable prediction: {hyp.get('testable_prediction', '')}")
            citations = hyp.get("citations") or []
            if citations:
                st.markdown(f"- Citations: {', '.join(citations)}")
            st.divider()
        return

    if "reviews" in detail:
        for review in detail["reviews"]:
            weighted = (
                0.3 * float(review.get("novelty", 0))
                + 0.4 * float(review.get("plausibility", 0))
                + 0.3 * float(review.get("testability", 0))
            )
            st.markdown(
                f"**{review.get('hypothesis_id')}** · "
                f"Novelty {review.get('novelty')} / "
                f"Plausibility {review.get('plausibility')} / "
                f"Testability {review.get('testability')} · "
                f"Weighted {weighted:.2f}"
            )
            st.caption(review.get("comments", ""))
        return

    if "top_hypotheses" in detail:
        st.write("**Top hypotheses**")
        for hyp in detail["top_hypotheses"]:
            st.markdown(f"- [{hyp.get('id')}] {hyp.get('title')}")
        debates = detail.get("debates") or []
        if debates:
            st.write("**Pairwise debates**")
            for debate in debates:
                st.markdown(
                    f"- `{debate.get('winner_id')}` > `{debate.get('loser_id')}`: "
                    f"{debate.get('reason', '')}"
                )
        return

    if "proposal" in detail:
        proposal = detail["proposal"]
        st.write(proposal.get("executive_summary", ""))
        return

    st.json(detail)


tab_run, tab_history = st.tabs(["Run pipeline", "Usage"])

with tab_run:
    settings = render_sidebar()
    demo_case = settings["demo_case"]

    default_goal = demo_case["research_goal"] if demo_case else ""
    research_goal = st.text_area(
        "Research goal",
        value=default_goal,
        height=120,
        placeholder=(
            "e.g. Investigate whether metformin may confer neuroprotection in "
            "Alzheimer’s disease via improved mitochondrial function"
        ),
    )

    col1, col2 = st.columns(2)
    with col1:
        max_iterations = st.number_input(
            "Evolution iterations",
            min_value=1,
            max_value=3,
            value=settings["ablation"].get("max_iterations", config.MAX_ITERATIONS),
        )
    with col2:
        st.info(f"Current mode: `{settings['ablation_mode']}`")

    if st.button("🚀 Start AI-Coscientist", type="primary", use_container_width=True):
        if not ensure_api_key():
            st.stop()
        if not research_goal.strip():
            st.warning("Please enter a research goal.")
            st.stop()

        supervisor = Supervisor()
        session_factory = init_db()
        project_id = str(uuid.uuid4())

        status_box = st.empty()
        progress = st.progress(0.0)
        timeline = st.container()
        done_names: list[str] = []

        expected_steps = max(6, int(max_iterations) * 3 + 3)

        def on_step(step):
            label = step_label(step.name)

            if step.status == "running":
                status_box.info(f"⏳ Running: **{label}** …")
                return

            if step.status == "skipped":
                status_box.warning(f"⏭ Skipped: **{label}** (current ablation mode)")
                with timeline:
                    st.caption(f"⏭ {label} · skipped")
                done_names.append(step.name)
                progress.progress(min(len(done_names) / expected_steps, 0.95))
                return

            status_box.success(f"✅ Completed: **{label}**")
            with timeline:
                with st.expander(f"✅ {label}", expanded=False):
                    render_step_detail(step.name, step.detail or {})
            done_names.append(step.name)
            progress.progress(min(len(done_names) / expected_steps, 0.95))

        with st.spinner("Multi-agent pipeline running…"):
            proposal, _steps = supervisor.run_pipeline(
                research_goal=research_goal.strip(),
                max_iterations=int(max_iterations),
                cache_key=demo_case["id"] if demo_case else None,
                offline=settings["offline"],
                use_literature=settings["ablation"]["use_literature"],
                use_reflection=settings["ablation"]["use_reflection"],
                use_ranking=settings["ablation"]["use_ranking"],
                use_evolution=settings["ablation"]["use_evolution"],
                on_step=on_step,
            )

        progress.progress(1.0)
        status_box.success("🎉 Pipeline finished")

        try:
            save_project_result(
                session_factory,
                project_id,
                research_goal.strip(),
                proposal.model_dump(mode="json"),
            )
        except Exception as exc:
            st.warning(
                f"Result generated, but saving to the local database failed "
                f"(display is unaffected): {exc}"
            )

        st.divider()
        st.subheader("Executive summary")
        st.write(proposal.executive_summary)

        st.subheader("Top hypotheses")
        for hypothesis in proposal.top_hypotheses:
            with st.expander(f"[{hypothesis.id}] {hypothesis.title}", expanded=True):
                st.markdown(f"**Mechanism:** {hypothesis.mechanism}")
                st.markdown(f"**Testable prediction:** {hypothesis.testable_prediction}")
                st.markdown(f"**Citations:** {', '.join(hypothesis.citations) or 'None'}")

        st.subheader("Suggested experiments")
        for index, experiment in enumerate(proposal.suggested_experiments, start=1):
            st.markdown(f"{index}. {experiment}")

        st.subheader("Limitations and risks")
        st.write(proposal.limitations_and_risks)

        markdown_report = (
            f"# Research Proposal\n\n"
            f"## Goal\n{proposal.goal}\n\n"
            f"## Summary\n{proposal.executive_summary}\n\n"
            f"## Suggested experiments\n"
            + "\n".join(f"- {item}" for item in proposal.suggested_experiments)
            + f"\n\n## Limitations and risks\n{proposal.limitations_and_risks}\n"
        )
        st.download_button(
            "Download Markdown proposal",
            data=markdown_report,
            file_name="research_proposal.md",
            mime="text/markdown",
        )

with tab_history:
    st.markdown(
        """
        ## Quick start

        1. Install deps: `pip install -r requirements.txt`
        2. Copy env file: `copy .env.example .env`
        3. Put your [DeepSeek API Key](https://platform.deepseek.com) in `.env`
        4. Launch: `streamlit run app.py`

        ## APIs used

        | API | Purpose | Required |
        |-----|---------|----------|
        | DeepSeek Chat API | Reasoning for 4 agents | ✅ Required |
        | Semantic Scholar | Literature search | Recommended |
        | PubMed E-utilities | Literature fallback | Optional |

        ## Local assets

        - `prompts/` — agent prompt templates
        - `data/demo_cases.json` — demo research questions
        - `data/paper_cache/` — offline literature cache
        - `data/ablation_configs.json` — ablation experiment configs

        ## Core ideas

        - **Multi-agent collaboration**: Generation → Reflection → Ranking → Evolution
        - **Generate–Debate–Evolve**: simulates iterative scientific work
        - **Literature grounding**: hypotheses should cite retrieved abstracts
        - **Simplified tournament**: weighted scores + LLM pairwise debate
        """
    )
