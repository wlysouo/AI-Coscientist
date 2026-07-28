# AI-Coscientist：面向本科实践的多智能体科研假设生成与评价系统

**摘要：** 科学假设的提出、评审与迭代是现代科研的核心环节，但普通大语言模型（LLM）对话往往只能给出一次性答案，难以模拟“提出—质疑—筛选—改进”的科研过程。本文介绍本科实践系统 **AI-Coscientist**，其参考 Google DeepMind Co-Scientist 的 Generate–Debate–Evolve 思想，以 DeepSeek 大模型为推理引擎，构建由 Generation、Reflection、Ranking、Evolution 四个专用智能体与 Supervisor 调度器组成的同步流水线，并结合 Semantic Scholar / PubMed 文献检索与 Streamlit 可视化交互。系统支持消融实验配置，可对比完整流水线与去掉文献、评审或进化模块后的输出差异。案例实验表明，多智能体协作能够生成带文献引用的可检验假设，并通过三维评分与两两辩论实现假设筛选；同时，文献检索失败时的软降级策略保证了演示可用性，但也削弱了 grounding 效果。本文给出系统架构、实现要点、实验结果与局限，为同类本科 AI 科研助手项目提供可复现参考。

**关键词：** 多智能体系统；科学假设生成；大语言模型；文献检索；消融实验；AI 协作科学家

---

## 1 引言

近年来，大语言模型在文献综述、实验方案草拟与科学问答中展现出显著能力，但“单轮对话式”使用方式与真实科研流程存在落差：科学家通常需要在多条候选假设之间辩论、依据证据修订观点，并在有限计算资源下迭代改进方案。Google 等机构提出的 AI Co-Scientist / Co-Scientist 系统，将科研推理拆解为生成、反思、排名、进化等专用智能体，并通过锦标赛式比较提升假设质量[1][2][3]。

本科课程场景下，完整复现企业级异步任务队列、向量数据库与多模型路由成本过高。因此，本文在保留 **多智能体协作、Generate–Debate–Evolve 闭环、文献 grounding、虚拟同行评审与简化锦标赛** 等核心创新点的前提下，实现轻量级系统 AI-Coscientist：采用 Python + Streamlit + SQLite，以 DeepSeek API 完成推理，以公开学术检索 API 提供文献上下文，并提供可配置的消融实验入口，便于课程报告与答辩演示。

本文主要贡献如下：

1. 给出面向本科作业的 Co-Scientist 简化架构与可运行实现；
2. 设计 Reflection 三维评分与 Ranking 两两辩论相结合的假设评价机制，并分析二者结果不一致的原因；
3. 通过消融实验框架验证文献检索、评审与多智能体编排的作用；
4. 给出基于真实 Nature 系列当日生物医学论文的假设生成与打分案例。

---

## 2 相关工作

### 2.1 AI 协作科学家与多智能体科研系统

Gottweis 等提出的 AI co-scientist 以 Gemini 为骨干，通过 Supervisor 与 Generation、Reflection、Ranking、Evolution、Proximity、Meta-review 等智能体协作，面向生物医学等领域生成新颖假设与研究提案，并强调测试时计算扩展（test-time compute）[1]。DeepMind 后续在 Nature 发表 Co-Scientist 相关工作，进一步阐述异步任务框架、上下文记忆与锦标赛评价等机制[2][3]。该类系统启发了“把科学方法编码为 Agent 流水线”的设计范式。

### 2.2 LLM 智能体与工具增强推理

ReAct 等框架表明，将推理与工具调用交错可提高复杂任务表现[4]。在科研场景中，检索增强生成（RAG）与文献 API 被广泛用于降低幻觉、提高可追溯性[5]。Semantic Scholar Academic Graph API 与 NCBI E-utilities（PubMed）为开放学术检索提供了可程序化接口[6][7]。

### 2.3 假设评价与成对比较

科学共同体长期依赖同行评议；在计算系统中，成对比较与 Elo 类锦标赛被用于从候选集合中筛选优质方案[1]。本项目采用“加权绝对分初筛 + LLM 成对辩论”的简化版，以控制本科实现复杂度，同时保留相对排序思想。

---

## 3 系统总体设计

### 3.1 设计目标与简化原则

系统目标是：用户输入自然语言研究目标后，自动完成文献检索、假设生成、虚拟评审、锦标赛排名、假设进化与研究提案合成，并在 Web 界面可视化全过程。

相对完整版 Co-Scientist，本科版做了如下简化：

| 完整版思路 | 本项目简化 |
|------------|-----------|
| 6+ Agent + Meta-review | 4 Agent + Supervisor 模板合成提案 |
| 异步任务队列 | 同步 pipeline |
| PostgreSQL + 向量库 | SQLite + 摘要直灌 Prompt |
| 复杂 Elo 联赛 | 加权分初筛 + 两两辩论 |
| 独立前端工程 | Streamlit 单页应用 |

### 3.2 架构概览

系统分为三层：

1. **展示层**：Streamlit 应用（`app.py`），提供案例选择、消融模式、离线文献缓存、步骤时间线与提案导出；
2. **编排与智能体层**：Supervisor 调用 Generation → Reflection → Ranking → Evolution，并循环有限轮次；
3. **工具与数据层**：DeepSeek LLM 客户端、Semantic Scholar / PubMed 检索、本地 `paper_cache`、Prompt 模板与 SQLite 持久化。

核心流程如图所示（文字描述）：

```
研究目标
  → 文献检索（可失败降级）
  → Generation（3–5 条假设）
  → Reflection（三维评分）
  → Ranking（前4名两两辩论 → Top-2）
  → Evolution（改进假设）
  → （可选再一轮 Debate）
  → 研究提案合成
```

### 3.3 智能体职责

**Generation Agent** 依据研究目标与文献摘要，输出结构化假设（标题、机制、可验证预测、引用）。  
**Reflection Agent** 对每条假设从新颖性、合理性、可实验性打 1–5 分并给出评语。  
**Ranking Agent** 先按

\[
s = 0.3\cdot \text{novelty} + 0.4\cdot \text{plausibility} + 0.3\cdot \text{testability}
\]

初筛前 4 名，再进行两两 LLM 辩论，按胜场选出 Top-2。  
**Evolution Agent** 根据评审意见改进 Top 假设。  
**Supervisor** 负责状态推进、消融开关与最终提案 JSON 规范化。

---

## 4 关键实现

### 4.1 模型与接口

推理统一经 OpenAI 兼容接口调用 DeepSeek（`base_url=https://api.deepseek.com`），当前默认模型为 `deepseek-v4-flash`。各 Agent Prompt 存放于 `prompts/`，便于版本管理与消融对比。

### 4.2 文献检索与降级策略

检索顺序为：Semantic Scholar → PubMed → 本地缓存。默认 `PAPERS_PER_SEARCH=5`。当全部失败时，系统注入提示语“未检索到相关文献，请基于已有科学知识谨慎推理”，**流水线仍继续运行**。该策略保证演示不中断，但会削弱文献 grounding，消融实验中应优先使用离线缓存以控制变量。

### 4.3 数据持久化

项目结果写入 SQLite。为避免不同运行复用短假设编号（如 `H2_v2`）导致主键冲突，假设记录主键采用 `项目ID:假设编号` 形式。

### 4.4 消融实验配置

`data/ablation_configs.json` 定义四种模式：

- `full_pipeline`：完整流水线；
- `no_literature`：关闭文献检索；
- `no_reflection`：关闭虚拟评审（使用默认分）；
- `single_agent_baseline`：仅 Generation，关闭评审、排名与进化。

Streamlit 侧边栏可直接切换模式，对应参数传入 `Supervisor.run_pipeline`。

### 4.5 界面交互

针对早期版本中“running 空 JSON + completed 双卡片”的问题，界面改为：运行中仅更新状态条；完成后展示可读结果（文献列表、假设、评分、辩论摘要），避免空 `{}` 干扰。

---

## 5 实验与结果

### 5.1 演示案例：药物重定位类问题

以“二甲双胍是否可能通过改善线粒体功能对阿尔茨海默病产生神经保护作用”为研究目标，在离线文献缓存条件下运行完整流水线。系统能够输出结构化假设、三维评审、辩论记录与含实验建议的研究提案，说明端到端闭环可行。

### 5.2 基于 Nature 系列当日论文的假设生成与打分

以 2026-07-25 发布的 Nature 正刊/子刊生物医学论文为文献源（包括 npj Genomic Medicine、Scientific Reports、npj Cardiovascular Health 等）[8][9][10][11][12][13]，生成 5 条新假设（N1–N5），并使用 Reflection + Ranking 打分。结果摘要如下：

| 假设 | 加权分 | 辩论胜场 | 最终名次 |
|------|--------|----------|----------|
| N2 COL18A1 与 Moyamoya 样狭窄 | 4.10 | 3 | 1 |
| N1 cfRNA 预测术后钙化进展 | 4.30 | 1 | 2 |
| N4 富氢液体抑制 IL-17A–NLRP3–EMT | 4.30 | 1 | 3 |
| N3 poly(A)-depleted 捕获痴呆 circRNA | 3.90 | 1 | 4 |
| N5 衰老内皮增殖与热打击肝损伤 | 3.75 | 0 | 5 |

可见 **加权分最高者未必锦标赛第一**：评审给出绝对质量画像，锦标赛给出相对优先序。N2 因机制与可验证路径在成对比较中占优而夺冠，尽管其加权分略低于 N1/N4。这与系统设计一致，也提示报告中应同时呈现两种评价结果。

### 5.3 消融实验建议协议

固定同一研究目标与离线文献设置，依次运行四种模式，对比：引用完整性、机制具体性、幻觉程度与提案结构。预期模式效应为：

- `full_pipeline` 相对 `single_agent_baseline` 更完整、更可检验；
- `no_literature` 引用与证据链变弱；
- `no_reflection` 筛选质量下降。

### 5.4 工程问题与修复

开发过程中修复了三类典型问题：（1）Streamlit 顶层脚本误用 `nonlocal` 导致语法错误；（2）running/completed 双事件造成空面板；（3）假设短 ID 全局主键冲突。这些问题的解决提升了系统可用性，也体现了软件工程在 AI 应用落地中的重要性。

---

## 6 讨论

### 6.1 创新点保留情况

本项目在本科约束下保留了 Co-Scientist 的关键思想：多智能体分工、Generate–Debate–Evolve、文献 grounding、虚拟评审与成对筛选、人类可配置目标与消融对比。未实现的部分包括大规模异步计算扩展、完整 Elo 联赛、Proximity 聚类与 Meta-review 独立 Agent，这些可作为后续课程扩展。

### 6.2 局限

1. 文献检索依赖外部 API，可能返回 0 篇；软降级会掩盖 grounding 失效；  
2. 评审与排名均为 LLM 评判，存在主观性与随机性，缺乏人类专家金标准；  
3. 假设“新颖性”未经系统的文献查重与实验验证；  
4. 默认仅检索 5 篇文献，覆盖面有限；  
5. 安全护栏仍较初步，危险实验指令需人工把关。

### 6.3 伦理说明

系统定位为科研辅助工具，输出不构成临床或实验操作建议；所有假设需经人类研究者审查后方可用于真实实验设计。

---

## 7 结论

本文介绍了 AI-Coscientist——一个面向本科实践的多智能体科研假设生成与评价系统。系统以 DeepSeek 为推理核心，实现文献增强的假设生成、三维虚拟评审、两两锦标赛筛选与假设进化，并通过 Streamlit 提供可演示界面与消融实验入口。案例结果表明，系统能够完成端到端科研辅助闭环，并揭示绝对评分与相对辩论排序之间的差异。未来工作包括：加强文献硬校验、引入人类反馈闭环、扩展评测集，以及在可控条件下比较不同基础模型对假设质量的影响。

---

## 参考文献

[1] Gottweis J, Weng W-H, Daryin A, et al. Towards an AI co-scientist[J/OL]. arXiv preprint arXiv:2502.18864, 2025. https://arxiv.org/abs/2502.18864  

[2] Google DeepMind. Co-Scientist: A multi-agent AI partner to accelerate research[EB/OL]. 2026. https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/  

[3] Google Research. Accelerating scientific breakthroughs with an AI co-scientist[EB/OL]. https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/  

[4] Yao S, Zhao J, Yu D, et al. ReAct: Synergizing reasoning and acting in language models[C]//International Conference on Learning Representations (ICLR), 2023.  

[5] Lewis P, Perez E, Piktus A, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks[C]//Advances in Neural Information Processing Systems (NeurIPS), 2020, 33: 9459-9474.  

[6] Semantic Scholar. Academic Graph API Documentation[EB/OL]. https://api.semanticscholar.org/api-docs/  

[7] NCBI. Entrez Programming Utilities Help (E-utilities)[EB/OL]. https://www.ncbi.nlm.nih.gov/books/NBK25497/  

[8] Wei J, Lan T, Zhu Y, et al. Circulating cell-free RNA signatures associate with plaque calcification in advanced carotid atherosclerosis[J]. npj Genomic Medicine, 2026. DOI: 10.1038/s41525-026-00598-5.  

[9] Cabello E M, Steindl K, Ivanovski I, et al. Rare variant enrichment analysis in pediatric European Moyamoya Angiopathy patients unveils novel candidate susceptibility genes[J]. npj Genomic Medicine, 2026. DOI: 10.1038/s41525-026-00599-4.  

[10] Knyshov A, Hu J, Lin M, et al. Characterizing circular and linear non-coding RNA in human aged brains and their association with dementia[J]. Scientific Reports, 2026. DOI: 10.1038/s41598-026-64189-1.  

[11] Zhang Y, Huang X, Zhang Z, et al. NLRP3 participates in IL-17A-induced epithelial-mesenchymal transition in human nasal epithelial cells of chronic rhinosinusitis with nasal polyps[J]. Scientific Reports, 2026. DOI: 10.1038/s41598-026-63068-z.  

[12] Intravenous hydrogen-rich acetated Ringer’s solution attenuates liver injury in heatstroke rats through endothelial glycocalyx preservation[J]. Scientific Reports, 2026. DOI: 10.1038/s41598-026-64047-0.  

[13] Proliferation dynamics of organotypic vascular endothelium during aging[J]. npj Cardiovascular Health, 2026. DOI: 10.1038/s44325-026-00148-z.  

[14] DeepSeek. DeepSeek API Documentation[EB/OL]. https://api-docs.deepseek.com/  

[15] Streamlit Inc. Streamlit documentation[EB/OL]. https://docs.streamlit.io/  

[16] The SQLAlchemy Team. SQLAlchemy 2.0 Documentation[EB/OL]. https://docs.sqlalchemy.org/  

[17] OpenAI. OpenAI API Reference (Chat Completions)[EB/OL]. https://platform.openai.com/docs/api-reference/chat  

[18] Wei J, Wang X, Schuurmans D, et al. Chain-of-thought prompting elicits reasoning in large language models[C]//Advances in Neural Information Processing Systems (NeurIPS), 2022.  

[19] Park J S, O'Brien J, Cai C J, et al. Generative agents: Interactive simulacra of human behavior[C]//Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST), 2023.  

[20] Wu Q, Bansal G, Zhang J, et al. AutoGen: Enabling next-gen LLM applications via multi-agent conversation[J/OL]. arXiv preprint arXiv:2308.08155, 2023.  

---

## 附录 A 系统运行方式

```text
pip install -r requirements.txt
# 配置 .env 中 DEEPSEEK_API_KEY 与 LLM_MODEL=deepseek-v4-flash
streamlit run app.py
```

## 附录 B 主要代码目录

```text
ai-coscientist/
├── app.py                 # Streamlit 界面
├── agents/                # Generation / Reflection / Ranking / Evolution
├── core/supervisor.py     # 流水线编排
├── tools/literature.py    # 文献检索
├── prompts/               # Agent Prompt
├── data/ablation_configs.json
└── docs/project_paper.md  # 本文
```

## 附录 C 作者贡献说明（课程可用模板）

- 系统调研与架构设计  
- 多智能体流水线与 Prompt 工程  
- 文献检索与消融实验  
- 界面实现与论文撰写  

（请按实际分工填写姓名与贡献比例。）
