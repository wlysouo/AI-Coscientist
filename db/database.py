from __future__ import annotations

import json
from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

import config


class Base(DeclarativeBase):
    pass


class ProjectRecord(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String, default="")
    research_goal: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="completed")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class HypothesisRecord(Base):
    __tablename__ = "hypotheses"

    # 全局唯一：project_id + agent 假设编号（如 H2_v2）
    id: Mapped[str] = mapped_column(String, primary_key=True)
    project_id: Mapped[str] = mapped_column(String, index=True)
    label: Mapped[str] = mapped_column(String, default="")  # 原始假设编号，如 H2_v2
    generation: Mapped[int] = mapped_column(Integer, default=0)
    title: Mapped[str] = mapped_column(String)
    mechanism: Mapped[str] = mapped_column(Text)
    testable_prediction: Mapped[str] = mapped_column(Text)
    citations: Mapped[str] = mapped_column(Text, default="[]")
    elo_score: Mapped[float] = mapped_column(Float, default=1000.0)


class ReviewRecord(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(String)
    hypothesis_id: Mapped[str] = mapped_column(String)
    novelty: Mapped[float] = mapped_column(Float)
    plausibility: Mapped[float] = mapped_column(Float)
    testability: Mapped[float] = mapped_column(Float)
    comments: Mapped[str] = mapped_column(Text)


class AgentRunRecord(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(String)
    agent_name: Mapped[str] = mapped_column(String)
    input_summary: Mapped[str] = mapped_column(Text, default="")
    output_summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


def get_engine():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{config.DB_PATH}", echo=False)


def init_db() -> sessionmaker:
    """初始化数据库；若旧表缺少 label 列则重建 hypotheses 表。"""
    engine = get_engine()
    Base.metadata.create_all(engine)

    # 兼容旧库：hypotheses 无 label 列时重建该表
    with engine.begin() as conn:
        rows = conn.exec_driver_sql("PRAGMA table_info(hypotheses)").fetchall()
        columns = {row[1] for row in rows}
        if rows and "label" not in columns:
            conn.exec_driver_sql("DROP TABLE IF EXISTS hypotheses")
            Base.metadata.tables["hypotheses"].create(bind=conn)

    return sessionmaker(bind=engine)


def save_project_result(
    session_factory: sessionmaker,
    project_id: str,
    research_goal: str,
    proposal_data: dict,
) -> None:
    session = session_factory()
    try:
        session.add(
            ProjectRecord(
                id=project_id,
                title=research_goal[:80],
                research_goal=research_goal,
                status="completed",
            )
        )

        seen_labels: set[str] = set()
        for hypothesis in proposal_data.get("top_hypotheses", []):
            label = str(hypothesis.get("id") or "H")
            if label in seen_labels:
                continue
            seen_labels.add(label)

            # 跨项目唯一，避免 H2_v2 等短 ID 冲突
            record_id = f"{project_id}:{label}"
            session.add(
                HypothesisRecord(
                    id=record_id,
                    project_id=project_id,
                    label=label,
                    generation=hypothesis.get("generation", 0),
                    title=hypothesis["title"],
                    mechanism=hypothesis["mechanism"],
                    testable_prediction=hypothesis["testable_prediction"],
                    citations=json.dumps(hypothesis.get("citations", []), ensure_ascii=False),
                    elo_score=float(hypothesis.get("elo_score", 1000.0)),
                )
            )
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
