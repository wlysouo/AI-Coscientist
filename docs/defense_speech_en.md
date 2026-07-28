# AI-Coscientist · Defense Speech (English, ~20 min)

**How to use this script**
- Speak at a natural pace (~130–140 words/min). Total spoken text ≈ 2,600–2,800 words.
- Page markers refer to `docs/ppt/index.html` (15 slides, arrow keys to navigate).
- `(Live Demo)` means switch to Streamlit (`streamlit run app.py`).
- Bracket notes like `[pause]` / `[click Start]` are stage directions, not spoken.

**Suggested timing**
| Block | Minutes | Focus |
|-------|---------|--------|
| A. Open + agenda | 0:00–1:30 | PPT 01–02 |
| B. Live system walkthrough | 1:30–8:30 | Live Demo |
| C. Mechanism deep dive | 8:30–18:00 | PPT 03–14 |
| D. Close | 18:00–20:00 | PPT 15 + thank you |

---

## A. Opening (0:00–1:30)

**(PPT page 01 · Cover)**  
Good morning / afternoon, everyone. My name is ________, and today I will present **AI-Coscientist**—an undergraduate multi-agent system that encodes the scientific method as a runnable pipeline: **Generate, Debate, and Evolve**.

The talk has two parts. First, I will **demonstrate the live system**, so you can see what a user actually experiences. Then I will switch to this deck and **explain the mechanism**—architecture, agents, evaluation, ablation, and limits.

**(PPT page 02 · Index)**  
Here is the map. Chapter one: the problem and design goals. Chapter two: architecture, pipeline, and agents. Chapter three: experiments, results, and honest limits. I will not read every bullet now—because the best way to start is to watch the system run.

*[Switch screen to Streamlit. Keep PPT ready for Part C.]*

---

## B. Live Demo — Using the System (1:30–8:30)

**(Live Demo · Streamlit home)**  
This is the Streamlit interface of AI-Coscientist. On the left, you see **Run settings**: demo cases, offline mode, and experiment mode. In the main panel, we enter a **research goal**.

For today’s demo, I will use the built-in case: **metformin and Alzheimer’s disease**—specifically, whether metformin may confer neuroprotection by improving mitochondrial function.  
*[Select “Metformin and Alzheimer’s disease” in Demo case.]*

I will turn on **Offline mode**, so literature comes from the local paper cache. That keeps the demo stable and fair for ablation-style comparison.  
*[Check “Offline mode”.]*

Experiment mode stays on **`full_pipeline`**—literature, reflection, ranking, and evolution all enabled. Evolution iterations: **two**.  
*[Confirm settings.]*

*(This live path corresponds later to PPT pages **07–08** for the five steps and six units, and page **11** for ablation switches.)*

Now I click **Start AI-Coscientist**.  
*[Click Start. Narrate while steps appear.]*

**(Live Demo · Literature search)**  
First step: **literature search**. The system queries Semantic Scholar / PubMed, or—in offline mode—loads cached abstracts. You should see a small set of papers, typically around five by default. Those abstracts become the grounding context for later agents.

If search returned zero papers, the pipeline would still continue with a caution message. That soft-fail is intentional for demos, but it weakens grounding—we will discuss that limit later *(PPT page 14)*.

**(Live Demo · Hypothesis generation)**  
Next: **Generation**. The Generation agent reads the goal plus literature context and proposes several structured hypotheses—each with a title, mechanism, testable prediction, and citations. Notice we are not asking a chatbot for “an answer.” We are asking for **candidates** that can be reviewed and compared.

**(Live Demo · Reflection)**  
Then **Reflection**—virtual peer review. Each hypothesis receives scores on **novelty, plausibility, and testability**, plus comments. These scores form a weighted quality portrait. They are useful, but they are not the final ranking.

**(Live Demo · Ranking)**  
Now **Ranking**. The system shortlists top candidates by weighted score, then runs **pairwise LLM debates**. The winner is decided by win count, not by the highest absolute score alone. If you later see a high-scoring hypothesis lose the tournament, that is not a bug—it is a design feature. *(Explained on PPT page 09 and illustrated on page 12.)*

**(Live Demo · Evolution)**  
**Evolution** revises the top hypotheses using review feedback—keeping strengths, fixing weaknesses, sometimes merging ideas. With two iterations, we may see a second reflection/ranking cycle.

**(Live Demo · Proposal)**  
Finally, the Supervisor synthesizes a **research proposal**: executive summary, top hypotheses, suggested experiments, and limitations. You can expand each hypothesis card and download a Markdown report.

So, in under a few minutes of wall-clock time—depending on the API—the user goes from a natural-language goal to a documented, multi-step research artifact. That is the product experience.

*[When the pipeline finishes, briefly scroll the summary, then switch back to the HTML deck.]*

Now that you have seen **what** it does, let me explain **how** and **why** it is built this way.

---

## C. Mechanism Deep Dive with the HTML Deck (8:30–18:00)

**(PPT page 03 · Problem)**  
The core claim is simple: **LLMs can answer. Science needs debate.**

Real research is propose → challenge → filter → revise. A single chat turn gives a one-shot answer. It is rarely a testable, traceable loop. Enterprise Co-Scientist systems use many agents, async queues, and heavy infrastructure. Undergrad projects cannot clone that. But we **can** keep the spine: multi-agent roles, literature grounding, and tournament-style selection.

**(PPT page 04 · Why now)**  
Why is this feasible now? Three reasons.  
First, **reasoning APIs**—DeepSeek and similar OpenAI-compatible endpoints—let a sync pipeline host multi-agent calls without a training cluster.  
Second, **open scholarly search**—Semantic Scholar and PubMed—give programmable literature access.  
Third, **pedagogy**: course reports need ablation. If I can turn modules off and watch quality drop, I can argue what each module contributes.

**(PPT page 05 · Design goals)**  
We constrained complexity with four goals: **Runnable** on one machine; **Comparable** via ablation modes; **Traceable** through citations, scores, debates, and exports; and **Degradable**, so empty literature search does not kill a live defense demo.

**(PPT page 06 · Three layers)**  
Architecturally, three layers.  
**Presentation**: Streamlit—the UI you just saw.  
**Orchestration**: the Supervisor driving Generation → Reflection → Ranking → Evolution.  
**Tools**: DeepSeek, literature APIs, paper cache, prompts, and SQLite.

**(PPT page 07 · Five sync steps)**  
This is the sync pipeline you watched live: Literature → Generate → Reflect → Rank → Evolve—then proposal synthesis. It is synchronous and bounded, not an enterprise async task graph. That is the undergraduate trade-off: clarity and demos over scale.

**(PPT page 08 · Six units)**  
Six collaborating units. Generation writes structured hypotheses. Reflection scores them. Ranking debates them. Evolution revises them. The Supervisor advances state and normalizes the proposal. Literature supplies grounding. Ranking is highlighted because relative comparison is where “priority” is decided.

**(PPT page 09 · Absolute ≠ tournament)**  
This is the evaluation dual track.  
**Track A—Reflection**: weighted score  
`s = 0.3·novelty + 0.4·plausibility + 0.3·testability`.  
It paints a quality portrait and shortlists candidates.  
**Track B—Ranking**: pairwise debate. It sets relative priority.  
Reports should show both. Highest absolute score need not win.

**(PPT page 10 · Tech stack)**  
Engineering baseline: four specialist agents plus Supervisor; five papers per search by default; one Streamlit app; sync pipeline mode. Persistence uses SQLite with keys like `project_id:label` to avoid ID collisions across runs.

**(PPT page 11 · Ablation)**  
Ablation is how we teach and evaluate the system.  
`full_pipeline` is the baseline.  
`no_literature` tests grounding.  
`no_reflection` tests review-based filtering.  
`single_agent` is Generation only.  
Controls: same goal, offline cache, same model. Metrics: citation completeness, mechanism specificity, hallucination, proposal structure. In the sidebar you already saw these modes—this slide is the scientific protocol behind that dropdown.

**(PPT page 12 · Nature case)**  
Here is a concrete result. Using Nature-family biomedical papers from 2026-07-25, we generated hypotheses N1–N5. N1 and N4 led with weighted score **4.30**, yet **N2** became champion with **three debate wins** at score 4.10. Tournament wins beat weighted scores. That validates the dual-track design: absolute quality and relative priority can diverge—and both matter.

**(PPT page 13 · Thesis)**  
So the thesis is: do not settle for answers. Demand **contestable hypotheses** and **switchable modules**. Ablation is not decoration. Kill literature—and grounding collapses. Kill reflection—and filtering dulls. Kill multi-agent flow—and the proposal degrades to one-shot generation. **Generate. Debate. Evolve.**

**(PPT page 14 · Limits)**  
Honesty matters. Three hard limits.  
One: literature soft-fail can mask lost grounding.  
Two: LLM judgments are subjective without a human gold standard.  
Three: novelty is unverified—no systematic dedup, no wet-lab validation. Outputs require human review before any experiment design. The system assists research; it does not replace scientists.

---

## D. Closing (18:00–20:00)

**(PPT page 15 · Closing / Takeaways)**  
To close: **Build the loop. Keep humans in charge.**

Three takeaways.  
**One**—a pipeline beats one-shot chat: Generate–Debate–Evolve turns hypotheses into iterable artifacts.  
**Two**—read both evaluation tracks: scores portrait quality; debates set priority.  
**Three**—ablation proves module value: switch something off, and the gap appears. That is the real argument of an undergraduate co-scientist system.

Thank you. I am happy to take questions—about the live demo, the dual evaluation, or the ablation design.

*[Q&A]*

---

## Quick cue card (one page)

| When | Do this | Say (short) |
|------|---------|-------------|
| Start | PPT 01 | Encode science as a pipeline |
| Agenda | PPT 02 | Demo first, then mechanism |
| Demo | Streamlit | Offline + full_pipeline → Start |
| After proposal | Back to PPT 03 | LLMs answer; science debates |
| Core story | PPT 07–09 | Five steps · six units · dual track |
| Evidence | PPT 11–12 | Ablation + N2 wins despite lower score |
| Honesty | PPT 14 | Soft-fail, LLM bias, unverified novelty |
| End | PPT 15 | Build the loop; humans in charge |

---

## Optional Q&A starters (if needed)

- **Why sync, not async?** Clarity and demos under undergrad constraints *(PPT 06–07)*.  
- **Why debate if we already have scores?** Absolute ≠ relative priority *(PPT 09, 12)*.  
- **Is soft-fail dangerous?** Yes for grounding fidelity; useful for demos; documented as a limit *(PPT 14)*.  
- **What would you add next?** Hard retrieval gate, human feedback loop, broader evaluation set *(PPT 14–15)*.
