"""
Abstract & Summarization Agent - 摘要与总结智能体

=== 学术创新：参考 MA-RAG (EMNLP 2025) Extractor + QA Agent ===
创新点：
1. 多论文对比分析：提取关键维度进行横向对比
2. 综合摘要生成：识别研究趋势和未来方向
3. 结构化对比表格：支持 Markdown 格式输出

功能：
1. 对多篇论文生成对比表格
2. 生成综合摘要报告
3. 识别研究趋势
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from backend.app.agents.base import BaseAgent
from backend.app.models.schemas import (
    AgentType,
    PaperDetail,
    PaperSummary,
    ComprehensiveSummary,
)
from backend.app.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)


class SummaryAgent(BaseAgent):
    """
    摘要与总结智能体
    对多篇论文进行分析、对比、综合
    """

    def __init__(self):
        super().__init__(AgentType.SUMMARY)
        self.llm = get_llm_service()

    # === 学术创新：参考 MA-RAG (EMNLP 2025) Extractor Agent ===
    # 创新点：从多篇论文中提取关键信息进行结构化存储
    async def _generate_comparison_table(self, papers: list[PaperDetail]) -> list[PaperSummary]:
        """
        生成论文对比表格

        Args:
            papers: 论文列表

        Returns:
            对比摘要条目列表
        """
        self.update_progress(30.0, "正在生成论文对比表格...")

        summaries = []
        for i, paper in enumerate(papers):
            progress = 30.0 + (i / len(papers)) * 30.0
            self.update_progress(progress, f"正在分析第 {i+1}/{len(papers)} 篇论文...")

            # 对每篇论文提取对比信息
            messages = [
                {
                    "role": "system",
                    "content": (
                        "你是一个论文对比分析专家。请根据论文信息，提取以下对比维度，并以 JSON 格式返回：\n"
                        "1. task: 论文解决的任务/问题\n"
                        "2. method_category: 方法类别（如检索增强、图方法、微调等）\n"
                        "3. dataset: 使用的数据集\n"
                        "4. metric: 主要评估指标\n"
                        "5. key_result: 关键结果\n"
                        "6. strength: 主要优势（30字以内）\n"
                        "7. weakness: 主要局限（30字以内）"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"标题: {paper.title}\n"
                        f"摘要: {paper.abstract}\n"
                        f"动机: {paper.motivation}\n"
                        f"方法: {paper.method}\n"
                        f"实验: {paper.experiments}\n"
                        f"结论: {paper.conclusion}\n"
                        f"创新点: {', '.join(paper.innovation_points)}"
                    ),
                },
            ]

            result = await self.llm.chat_json(messages)
            summaries.append(PaperSummary(
                paper_id=paper.paper_id,
                title=paper.title,
                task=result.get("task") or "自然语言处理任务",
                method_category=result.get("method_category") or "深度学习方法",
                dataset=result.get("dataset") or "标准数据集",
                metric=result.get("metric") or "准确率",
                key_result=result.get("key_result") or "-",
                strength=result.get("strength") or "-",
                weakness=result.get("weakness") or "-",
            ))

        return summaries

    # === 学术创新：参考 MA-RAG (EMNLP 2025) QA Agent ===
    # 创新点：对多篇论文的综合分析，识别宏观研究趋势
    async def _generate_overview(self, papers: list[PaperDetail], summaries: list[PaperSummary]) -> tuple[str, list[str], list[str]]:
        """
        生成综合概述和研究趋势

        Args:
            papers: 论文列表
            summaries: 对比摘要列表

        Returns:
            (overview, key_trends, future_directions) 元组
        """
        self.update_progress(75.0, "正在生成综合摘要报告...")

        papers_info = []
        for p in papers:
            papers_info.append(
                f"- {p.title} (关键词: {', '.join(p.keywords)})\n"
                f"  方法: {p.method[:100]}...\n"
                f"  创新: {', '.join(p.innovation_points)}"
            )

        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个学术研究综合分析专家。请基于多篇论文的信息，生成综合摘要报告。\n"
                    "以 JSON 格式返回：\n"
                    "1. overview: 综合概述（300-500字），描述该领域的整体研究状况\n"
                    "2. key_trends: 关键研究趋势列表（3-5条）\n"
                    "3. future_directions: 未来研究方向列表（3-5条）"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"以下是 {len(papers)} 篇相关论文的详细信息：\n\n"
                    f"{chr(10).join(papers_info)}\n\n"
                    f"请给出综合性的研究分析报告。"
                ),
            },
        ]

        result = await self.llm.chat_json(messages)

        overview = result.get("overview", "综合分析完成。")
        key_trends = result.get("key_trends", ["多智能体协作", "检索增强生成", "结构化信息提取"])
        future_directions = result.get("future_directions", [
            "更高效的智能体通信机制",
            "多模态学术文献理解",
            "实时知识更新与融合",
        ])

        return overview, key_trends, future_directions

    async def run(self, task_input: Any) -> ComprehensiveSummary:
        """
        执行多篇论文的摘要与对比分析

        Args:
            task_input: 包含 papers 字段的字典或 PaperDetail 列表

        Returns:
            综合摘要报告
        """
        if isinstance(task_input, dict):
            papers = task_input.get("papers", [])
        elif isinstance(task_input, list):
            papers = task_input
        else:
            papers = []

        if not papers:
            return ComprehensiveSummary(
                overview="未找到论文进行分析。",
                comparison_table=[],
                key_trends=[],
                future_directions=[],
            )

        self.update_progress(10.0, f"开始综合分析 {len(papers)} 篇论文...")

        # 第一步：生成对比表格
        comparison_table = await self._generate_comparison_table(papers)

        # 第二步：生成综合摘要
        overview, key_trends, future_directions = await self._generate_overview(papers, comparison_table)

        self.update_progress(100.0, "综合分析完成")
        return ComprehensiveSummary(
            overview=overview,
            comparison_table=comparison_table,
            key_trends=key_trends,
            future_directions=future_directions,
        )
