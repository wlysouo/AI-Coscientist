# -*- coding: utf-8 -*-
"""Generate visual assets and defense PPT for AI-Coscientist."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "ppt" / "assets"
OUT = ROOT / "docs" / "ppt" / "AI-Coscientist_Defense.pptx"
ASSETS.mkdir(parents=True, exist_ok=True)

# Theme colors
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
TEAL = RGBColor(0x31, 0x97, 0x95)
ORANGE = RGBColor(0xDD, 0x6B, 0x20)
PURPLE = RGBColor(0x80, 0x5A, 0xD5)
GREEN = RGBColor(0x2F, 0x85, 0x5A)
SLATE = RGBColor(0x33, 0x41, 0x55)
LIGHT = RGBColor(0xF7, 0xF4, 0xEF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_assets() -> None:
    title_f = font(42, True)
    h_f = font(28, True)
    b_f = font(22)

    # Cover
    img = Image.new("RGB", (1600, 900), "#1F3A5F")
    d = ImageDraw.Draw(img)
    for cx, cy, r, col in [
        (200, 180, 90, "#2B6CB0"),
        (1400, 200, 120, "#319795"),
        (300, 750, 140, "#805AD5"),
        (1300, 700, 100, "#DD6B20"),
    ]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.text((160, 300), "AI-Coscientist", fill="white", font=font(72, True))
    d.text((160, 410), "多智能体科研假设生成与评价系统", fill="#E2E8F0", font=font(40, True))
    d.text((160, 510), "Generate  →  Debate  →  Evolve", fill="#90CDF4", font=font(32))
    d.text((160, 600), "本科答辩演示", fill="#CBD5E1", font=b_f)
    img.save(ASSETS / "cover.png")

    # Architecture
    img = Image.new("RGB", (1600, 1000), "#F7F4EF")
    d = ImageDraw.Draw(img)
    d.text((60, 30), "AI-Coscientist 三层架构", fill="#1F3A5F", font=title_f)
    layers = [
        (80, 110, 1440, 180, "#DCEAF7", "#2B6CB0", "展示层 Presentation",
         "Streamlit UI · 研究目标 · 消融模式 · 步骤时间线 · 提案导出"),
        (80, 340, 1440, 300, "#E4F3E8", "#2F855A", "编排与智能体层 Orchestration", None),
        (80, 690, 1440, 240, "#F8E9D8", "#C05621", "工具与数据层 Tools / Data",
         "DeepSeek LLM · Semantic Scholar / PubMed · paper_cache · SQLite · prompts/"),
    ]
    for x, y, w, h, fill, edge, title, sub in layers:
        d.rounded_rectangle([x, y, x + w, y + h], radius=24, fill=fill, outline=edge, width=4)
        d.text((x + 30, y + 22), title, fill=edge, font=h_f)
        if sub:
            d.text((x + 30, y + 90), sub, fill="#334155", font=b_f)

    agents = ["Supervisor", "Generation", "Reflection", "Ranking", "Evolution"]
    ax0, ay, aw, ah, gap = 120, 440, 240, 130, 28
    for i, name in enumerate(agents):
        x = ax0 + i * (aw + gap)
        d.rounded_rectangle([x, ay, x + aw, ay + ah], radius=16, fill="#FFFFFF", outline="#2F855A", width=3)
        d.text((x + 28, ay + 48), name, fill="#1F3A5F", font=h_f)
        if i < len(agents) - 1:
            x2 = x + aw
            ymid = ay + ah // 2
            d.polygon([(x2 + 22, ymid), (x2 + 6, ymid - 12), (x2 + 6, ymid + 12)], fill="#2F855A")
    img.save(ASSETS / "arch.png")

    # Pipeline
    img = Image.new("RGB", (1600, 720), "#F7F4EF")
    d = ImageDraw.Draw(img)
    d.text((60, 30), "Generate → Debate → Evolve 流水线", fill="#1F3A5F", font=title_f)
    steps = [
        ("文献检索", "#2B6CB0"),
        ("Generation\n生成假设", "#319795"),
        ("Reflection\n三维评审", "#805AD5"),
        ("Ranking\n锦标赛", "#DD6B20"),
        ("Evolution\n假设进化", "#C53030"),
        ("研究提案", "#2F855A"),
    ]
    bw, bh, y = 200, 170, 200
    for i, (name, color) in enumerate(steps):
        x = 60 + i * 255
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=20, fill=color)
        lines = name.split("\n")
        ty = y + 55 if len(lines) == 1 else y + 40
        for j, line in enumerate(lines):
            d.text((x + 18, ty + j * 40), line, fill="white", font=h_f)
        if i < len(steps) - 1:
            d.polygon(
                [(x + bw + 30, y + bh // 2), (x + bw + 8, y + bh // 2 - 14), (x + bw + 8, y + bh // 2 + 14)],
                fill="#64748B",
            )
    d.text((60, 450), "迭代：Ranking Top-2 → Evolution → 再 Reflection/Ranking（默认最多 2 轮）", fill="#334155", font=b_f)
    d.text((60, 520), "消融开关可关闭：文献 / 评审 / 排名 / 进化", fill="#334155", font=b_f)
    d.text((60, 580), "single_agent_baseline：仅保留 Generation，作为单智能体对照", fill="#334155", font=b_f)
    img.save(ASSETS / "pipeline.png")

    # Ranking
    img = Image.new("RGB", (1400, 900), "#F7F4EF")
    d = ImageDraw.Draw(img)
    d.text((50, 30), "两阶段评价机理", fill="#1F3A5F", font=title_f)
    d.rounded_rectangle([50, 120, 650, 430], radius=20, fill="#E9D8FD", outline="#6B46C1", width=4)
    d.text((80, 150), "Stage A 绝对评分", fill="#6B46C1", font=h_f)
    d.text((80, 230), "novelty / plausibility / testability", fill="#334155", font=b_f)
    d.text((80, 300), "s = 0.3N + 0.4P + 0.3T", fill="#1F3A5F", font=h_f)
    d.text((80, 360), "取 Top-4 进入决赛", fill="#334155", font=b_f)

    d.rounded_rectangle([750, 120, 1350, 430], radius=20, fill="#FEEBC8", outline="#C05621", width=4)
    d.text((780, 150), "Stage B 相对辩论", fill="#C05621", font=h_f)
    d.text((780, 230), "两两对比 C(k,2)", fill="#334155", font=b_f)
    d.text((780, 300), "k=4 → 6 场辩论", fill="#1F3A5F", font=h_f)
    d.text((780, 360), "按胜场选出 Top-2", fill="#334155", font=b_f)

    d.rounded_rectangle([180, 520, 1220, 820], radius=20, fill="#FFFFFF", outline="#1F3A5F", width=3)
    d.text((230, 560), "关键结论：加权分最高 ≠ 锦标赛冠军", fill="#C53030", font=h_f)
    d.text((230, 640), "评审给“质量画像”，锦标赛给“优先序”", fill="#334155", font=b_f)
    d.text((230, 720), "案例：N1/N4 分最高(4.30)，N2 夺冠(胜场3)", fill="#334155", font=b_f)
    img.save(ASSETS / "ranking.png")

    # Ablation
    img = Image.new("RGB", (1500, 850), "#F7F4EF")
    d = ImageDraw.Draw(img)
    d.text((50, 30), "消融实验四种模式", fill="#1F3A5F", font=title_f)
    modes = [
        ("full_pipeline", "完整流水线", "#2F855A", "文献+评审+排名+进化"),
        ("no_literature", "去文献", "#DD6B20", "验证 grounding 作用"),
        ("no_reflection", "去评审", "#805AD5", "验证评分筛选作用"),
        ("single_agent", "单智能体", "#C53030", "仅 Generation 对照"),
    ]
    for i, (code, name, color, desc) in enumerate(modes):
        x = 60 + (i % 2) * 720
        y = 140 + (i // 2) * 320
        d.rounded_rectangle([x, y, x + 660, y + 260], radius=22, fill="#FFFFFF", outline=color, width=5)
        d.rounded_rectangle([x, y, x + 18, y + 260], radius=0, fill=color)
        d.text((x + 50, y + 40), name, fill=color, font=h_f)
        d.text((x + 50, y + 110), code, fill="#64748B", font=b_f)
        d.text((x + 50, y + 170), desc, fill="#334155", font=b_f)
    img.save(ASSETS / "ablation.png")

    # Tech stack
    img = Image.new("RGB", (1500, 800), "#F7F4EF")
    d = ImageDraw.Draw(img)
    d.text((50, 30), "技术栈与关键接口", fill="#1F3A5F", font=title_f)
    cards = [
        ("LLM", "DeepSeek API\nv4-flash", "#2B6CB0"),
        ("文献", "Semantic Scholar\nPubMed / 本地缓存", "#2F855A"),
        ("编排", "Supervisor\n同步 Pipeline", "#805AD5"),
        ("界面", "Streamlit\n步骤可视化", "#DD6B20"),
        ("存储", "SQLite\n项目级主键", "#C53030"),
        ("配置", "prompts/\nablation_configs", "#319795"),
    ]
    for i, (title, body, color) in enumerate(cards):
        x = 60 + (i % 3) * 470
        y = 140 + (i // 3) * 300
        d.rounded_rectangle([x, y, x + 430, y + 250], radius=20, fill=color)
        d.text((x + 30, y + 40), title, fill="white", font=h_f)
        by = y + 110
        for j, line in enumerate(body.split("\n")):
            d.text((x + 30, by + j * 40), line, fill="#F8FAFC", font=b_f)
    img.save(ASSETS / "stack.png")


def set_run(paragraph, text, size=20, bold=False, color=SLATE, font_name="Microsoft YaHei"):
    paragraph.clear()
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font_name
    return run


def add_bg(slide, color=LIGHT):
    fill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    fill.line.fill.background()
    fill.fill.solid()
    fill.fill.fore_color.rgb = color
    sp_tree = slide.shapes._spTree
    sp = fill._element
    sp_tree.remove(sp)
    sp_tree.insert(2, sp)


def add_title_bar(slide, title: str):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(1.05))
    bar.line.fill.background()
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    tf = bar.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    set_run(p, "  " + title, size=28, bold=True, color=WHITE)


def add_bullets(slide, items, left=0.7, top=1.4, width=12, size=20):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5.5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        p.space_after = Pt(10)
        set_run(p, "•  " + item, size=size, color=SLATE)


def add_image(slide, path: Path, left, top, width=None, height=None):
    kwargs = {"image_file": str(path), "left": Inches(left), "top": Inches(top)}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    slide.shapes.add_picture(**kwargs)


def build_ppt() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1 Cover
    s = prs.slides.add_slide(blank)
    add_image(s, ASSETS / "cover.png", 0, 0, width=13.333, height=7.5)
    box = s.shapes.add_textbox(Inches(0.8), Inches(6.5), Inches(11), Inches(0.6))
    set_run(box.text_frame.paragraphs[0], "答辩人：________    指导教师：________    日期：2026", size=16, color=WHITE)

    # 2 Agenda
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "目录 Contents")
    agenda = [
        "01  研究背景与问题",
        "02  相关工作与设计目标",
        "03  系统架构与核心机理",
        "04  关键实现与技术栈",
        "05  实验、消融与案例结果",
        "06  总结、局限与展望",
    ]
    add_bullets(s, agenda, top=1.5, size=26)

    # 3 Background
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "01  研究背景与问题")
    add_bullets(
        s,
        [
            "科研需要：提出 → 质疑 → 筛选 → 改进，而不是一次性问答",
            "普通 ChatGPT 式用法缺少可审计的多智能体过程",
            "Google Co-Scientist 用专用 Agent + 锦标赛模拟科学方法",
            "本科约束：难复现异步队列、向量库、大规模 Elo 联赛",
            "本课题问题：在简化工程下，如何保留 Co-Scientist 核心创新？",
        ],
        top=1.4,
        size=22,
    )

    # 4 Goals
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "02  设计目标：保留的核心创新")
    add_bullets(
        s,
        [
            "多智能体分工：Generation / Reflection / Ranking / Evolution",
            "Generate–Debate–Evolve 闭环，而非单次生成",
            "文献 grounding（Semantic Scholar / PubMed / 本地缓存）",
            "虚拟同行评审 + 简化成对锦标赛",
            "可配置消融实验，支持课程报告对照",
        ],
        top=1.4,
        size=22,
    )

    # 5 Architecture image
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "03  系统架构（三层）")
    add_image(s, ASSETS / "arch.png", 0.55, 1.2, width=12.2)

    # 6 Pipeline image
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "03  核心流水线")
    add_image(s, ASSETS / "pipeline.png", 0.45, 1.15, width=12.4)

    # 7 Agents detail
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "03  各智能体职责")
    add_bullets(
        s,
        [
            "Supervisor：调度、消融分支、步骤事件发射、提案合成与 JSON 规范化",
            "Generation：目标+文献 → 3–5 条结构化假设（机制/预测/引用）",
            "Reflection：新颖性 / 合理性 / 可实验性 三维打分 + 评语",
            "Ranking：加权分初筛 Top-4 → 两两辩论 → Top-2",
            "Evolution：按评审意见改进假设，generation+1，可再迭代",
        ],
        top=1.35,
        size=21,
    )

    # 8 Ranking mechanism
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "03  评价机理：绝对分 vs 相对辩论")
    add_image(s, ASSETS / "ranking.png", 0.9, 1.15, width=11.5)

    # 9 Tech stack
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "04  技术栈")
    add_image(s, ASSETS / "stack.png", 0.7, 1.15, width=12.0)

    # 10 Literature
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "04  文献检索机理")
    add_bullets(
        s,
        [
            "级联：离线缓存 → Semantic Scholar → PubMed → 再回缓存",
            "默认 PAPERS_PER_SEARCH = 5，摘要截断后注入 Prompt",
            "软失败：0 篇仍继续（提示“基于已有知识谨慎推理”）",
            "消融实验务必勾选离线模式，避免 API 波动干扰对照",
            "SQLite 主键用 项目ID:假设编号，避免 H2_v2 跨运行冲突",
        ],
        top=1.35,
        size=21,
    )

    # 11 Ablation
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "05  消融实验怎么做")
    add_image(s, ASSETS / "ablation.png", 0.7, 1.15, width=12.0)

    # 12 Ablation protocol
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "05  消融实验操作协议")
    add_bullets(
        s,
        [
            "固定：同一研究目标、离线文献、迭代轮数、同一模型",
            "依次运行 4 种模式，截图步骤卡片并下载提案",
            "对比维度：引用完整性 / 机制具体性 / 幻觉 / 提案结构",
            "预期：full > baseline；no_literature 引用变弱；no_reflection 筛选变差",
            "界面入口：Streamlit 左侧「实验模式」下拉框",
        ],
        top=1.35,
        size=21,
    )

    # 13 Results Nature
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "05  案例结果：Nature 当日论文假设打分")
    add_bullets(
        s,
        [
            "文献源：2026-07-25 Nature 正刊/子刊生物医学论文",
            "生成假设 N1–N5，Reflection + Ranking 打分",
            "加权分最高：N1 / N4（4.30）",
            "锦标赛冠军：N2（胜场 3）—— COL18A1 / Moyamoya 相关",
            "结论：质量画像 ≠ 优先排序，符合两阶段评价设计",
        ],
        top=1.35,
        size=21,
    )

    # 14 Demo metformin
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "05  端到端 Demo 案例")
    add_bullets(
        s,
        [
            "目标：二甲双胍是否可能通过改善线粒体功能保护 AD",
            "离线缓存文献 → 生成/评审/排名/进化 → 输出研究提案",
            "界面展示：状态条 + 完成卡片（假设/评分/辩论可读化）",
            "工程修复：nonlocal 语法错误、空 {} running 卡片、主键冲突",
            "启动：streamlit run app.py",
        ],
        top=1.35,
        size=21,
    )

    # 15 Deliverables
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "项目交付物")
    add_bullets(
        s,
        [
            "可运行系统：agents / core / tools / Streamlit UI",
            "论文：docs/latex/main.tex（英文）与 main_zh.tex（中文）",
            "实验数据：nature_today_hypotheses.json / scores.json",
            "消融配置：data/ablation_configs.json",
            "本答辩 PPT：docs/ppt/AI-Coscientist_答辩报告.pptx",
        ],
        top=1.35,
        size=22,
    )

    # 16 Summary
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "06  总结")
    add_bullets(
        s,
        [
            "在本科约束下落地了 Co-Scientist 的 Generate–Debate–Evolve",
            "用类型化对象与 Supervisor 控制面保证过程可审计",
            "两阶段评价解释了“高分”与“夺冠”可以不同",
            "消融框架可定量对照文献、评审、多智能体的贡献",
            "定位：教学型科研助手，而非自主科学家",
        ],
        top=1.35,
        size=22,
    )

    # 17 Limitations
    s = prs.slides.add_slide(blank)
    add_bg(s)
    add_title_bar(s, "06  局限与展望")
    add_bullets(
        s,
        [
            "局限：检索可能为 0；LLM 裁判缺专家金标准；新颖性未湿实验验证",
            "局限：安全护栏较弱，输出必须人工审核",
            "展望：硬检索门控、人类反馈闭环、假设谱系图、标准化评测集",
            "展望：比较不同基础模型对假设质量的影响",
        ],
        top=1.5,
        size=22,
    )

    # 18 Q&A
    s = prs.slides.add_slide(blank)
    add_image(s, ASSETS / "cover.png", 0, 0, width=13.333, height=7.5)
    box = s.shapes.add_textbox(Inches(0.8), Inches(2.8), Inches(11.5), Inches(2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p, "谢谢老师！", size=54, bold=True, color=WHITE)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    set_run(p2, "欢迎提问  Q & A", size=28, color=RGBColor(0x90, 0xCD, 0xF4))

    prs.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    make_assets()
    build_ppt()
