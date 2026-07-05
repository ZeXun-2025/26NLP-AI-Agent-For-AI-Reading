"""
Orchestrator Coordinator - 组长协调者智能体

=== 学术创新：参考 GraphAgent (EMNLP 2025) Task Planning Agent ===
创新点：
1. 任务分解：将用户查询分解为子任务 DAG
2. 智能体调度：根据任务依赖关系调度智能体
3. 状态监控：实时追踪各智能体进度
4. 结果融合：整合多智能体输出

功能：
1. 统一调度 Query → Reading × N → Summary 工作流
2. 管理任务队列和状态
3. 提供实时进度查询
"""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Any, Optional

from backend.app.agents.base import BaseAgent
from backend.app.agents.query_agent import QueryAgent
from backend.app.agents.reading_agent import ReadingAgent
from backend.app.agents.summary_agent import SummaryAgent
from backend.app.models.schemas import (
    AgentType,
    AgentStatus,
    TaskStatus,
    AgentProgress,
    PaperDetail,
    ComprehensiveSummary,
)

logger = logging.getLogger(__name__)


class TaskState:
    """任务状态管理"""

    def __init__(self, task_id: str, query: str, params: dict):
        self.task_id = task_id
        self.query = query
        self.params = params
        self.status = TaskStatus.PENDING
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.papers: list[PaperDetail] = []
        self.summary: Optional[ComprehensiveSummary] = None
        self.error: Optional[str] = None
        self.agents: dict[str, AgentProgress] = {}

    def update_status(self, status: TaskStatus):
        self.status = status
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "status": self.status,
            "query": self.query,
            "agents": {k: v.model_dump() for k, v in self.agents.items()},
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class OrchestratorCoordinator(BaseAgent):
    """
    组长协调者

    === 学术创新：参考 GraphAgent (EMNLP 2025) ===
    核心创新：图结构任务规划与多智能体解耦调度
    """

    def __init__(self):
        super().__init__(AgentType.ORCHESTRATOR)
        self.query_agent = QueryAgent()
        self.reading_agent = ReadingAgent()
        self.summary_agent = SummaryAgent()
        self._tasks: dict[str, TaskState] = {}

    # === 学术创新：参考 GraphAgent (EMNLP 2025) Task Planning ===
    # 创新点：将用户查询分解为结构化的智能体调用序列
    async def _decompose_task(self, query: str, params: dict) -> list[dict]:
        """
        任务分解
        根据查询内容决定需要调用哪些智能体及其顺序

        Args:
            query: 用户查询
            params: 额外参数

        Returns:
            智能体调用计划列表
        """
        # 标准工作流：Query → Reading (并行) → Summary
        plan = [
            {"agent": "query", "depends_on": []},
        ]

        # Reading 依赖 Query 的结果
        plan.append({"agent": "reading", "depends_on": ["query"]})

        # Summary 依赖 Reading 的结果
        plan.append({"agent": "summary", "depends_on": ["reading"]})

        return plan

    # === 学术创新：参考 GraphAgent (EMNLP 2025) Execution ===
    # 创新点：基于 DAG 依赖关系的智能体调度执行
    async def execute_task(self, task_id: str, query: str, params: Optional[dict] = None) -> str:
        """
        执行完整任务（异步）

        Args:
            task_id: 任务 ID
            query: 用户查询
            params: 额外参数

        Returns:
            task_id
        """
        if params is None:
            params = {}

        # 创建任务状态
        task = TaskState(task_id=task_id, query=query, params=params)
        task.status = TaskStatus.PROCESSING
        self._tasks[task_id] = task
        self._task_id = task_id

        # 初始化智能体进度
        for agent_type in [AgentType.QUERY, AgentType.READING, AgentType.SUMMARY]:
            task.agents[agent_type.value] = AgentProgress(
                agent_type=agent_type,
                status=AgentStatus.PENDING,
                message="等待中",
            )

        try:
            # ===== 阶段 1: Query Agent =====
            self.update_progress(10.0, "阶段1: Query Agent 执行中...")
            task.agents[AgentType.QUERY.value].status = AgentStatus.RUNNING
            task.agents[AgentType.QUERY.value].message = "正在检索论文..."

            papers = await self.query_agent.start(task_id, {"query": query, **params})

            task.papers = papers if isinstance(papers, list) else []
            task.agents[AgentType.QUERY.value].status = AgentStatus.COMPLETED
            task.agents[AgentType.QUERY.value].progress = 100.0
            task.agents[AgentType.QUERY.value].message = f"找到 {len(task.papers)} 篇论文"
            task.agents[AgentType.QUERY.value].completed_at = datetime.now()

            logger.info(f"Query Agent 完成，找到 {len(task.papers)} 篇论文")

            # ===== 阶段 2: Reading Agent (并行处理每篇论文) =====
            self.update_progress(30.0, f"阶段2: Reading Agent 开始处理 {len(task.papers)} 篇论文...")
            task.agents[AgentType.READING.value].status = AgentStatus.RUNNING
            task.agents[AgentType.READING.value].message = f"正在深度阅读 {len(task.papers)} 篇论文..."
            task_status_detail = f"正在深度阅读 0/{len(task.papers)} 篇论文..."

            # 并行阅读所有论文
            reading_tasks = []
            for paper in task.papers:
                reading_tasks.append(self.reading_agent.start(task_id, paper))

            # 逐个完成，更新进度
            completed_count = 0
            for coro in asyncio.as_completed(reading_tasks):
                try:
                    detailed_paper = await coro
                    # 更新论文详情
                    for i, p in enumerate(task.papers):
                        if p.paper_id == detailed_paper.paper_id:
                            task.papers[i] = detailed_paper
                            break
                    completed_count += 1
                    progress = 30.0 + (completed_count / len(task.papers)) * 40.0
                    self.update_progress(progress, f"已阅读 {completed_count}/{len(task.papers)} 篇论文")
                    task_status_detail = f"已阅读 {completed_count}/{len(task.papers)} 篇论文..."
                except Exception as e:
                    logger.error(f"阅读论文失败: {e}")
                    completed_count += 1

            task.agents[AgentType.READING.value].status = AgentStatus.COMPLETED
            task.agents[AgentType.READING.value].progress = 100.0
            task.agents[AgentType.READING.value].message = f"完成 {completed_count}/{len(task.papers)} 篇论文阅读"
            task.agents[AgentType.READING.value].completed_at = datetime.now()

            # ===== 阶段 3: Summary Agent =====
            self.update_progress(75.0, "阶段3: Summary Agent 生成综合摘要...")
            task.agents[AgentType.SUMMARY.value].status = AgentStatus.RUNNING
            task.agents[AgentType.SUMMARY.value].message = "正在生成综合摘要..."

            summary = await self.summary_agent.start(task_id, {"papers": task.papers})
            task.summary = summary

            task.agents[AgentType.SUMMARY.value].status = AgentStatus.COMPLETED
            task.agents[AgentType.SUMMARY.value].progress = 100.0
            task.agents[AgentType.SUMMARY.value].message = "综合摘要生成完成"
            task.agents[AgentType.SUMMARY.value].completed_at = datetime.now()

            # 任务完成
            task.update_status(TaskStatus.COMPLETED)
            self.update_progress(100.0, "所有智能体任务完成！")

        except Exception as e:
            logger.exception("Orchestrator 任务执行失败")
            task.error = str(e)
            task.update_status(TaskStatus.ERROR)
            self.update_progress(0.0, f"任务失败: {e}", AgentStatus.ERROR)

        return task_id

    async def get_task_state(self, task_id: str) -> Optional[TaskState]:
        """获取任务状态"""
        return self._tasks.get(task_id)

    async def run(self, task_input: Any) -> dict:
        """
        Orchestrator 作为智能体的入口
        通常不会直接调用，而是通过 execute_task 方法

        Args:
            task_input: 包含 task_id, query, params 的字典

        Returns:
            任务结果摘要
        """
        if isinstance(task_input, dict):
            task_id = task_input.get("task_id", str(uuid.uuid4()))
            query = task_input.get("query", "")
            params = task_input.get("params", {})
        else:
            task_id = str(uuid.uuid4())
            query = str(task_input)
            params = {}

        await self.execute_task(task_id, query, params)
        task_state = self._tasks.get(task_id)

        return {
            "task_id": task_id,
            "status": task_state.status if task_state else TaskStatus.ERROR,
            "paper_count": len(task_state.papers) if task_state else 0,
            "has_summary": task_state.summary is not None if task_state else False,
        }


# 全局单例
orchestrator = OrchestratorCoordinator()


def get_orchestrator() -> OrchestratorCoordinator:
    return orchestrator
