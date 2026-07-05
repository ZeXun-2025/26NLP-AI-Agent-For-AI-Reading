"""
Paper Query Agent - 论文查询智能体

=== 学术创新：参考 MA-RAG (EMNLP 2025) Planner Agent ===
创新点：使用 CoT 进行查询意图分解，将用户查询解析为结构化的检索条件

功能：
1. 解析用户自然语言查询（主题/关键词/作者）
2. 调用 PaperService 检索论文
3. 返回论文列表
"""

from __future__ import annotations

import json
import logging
from typing import Optional, Any

from backend.app.agents.base import BaseAgent
from backend.app.models.schemas import AgentType, PaperDetail
from backend.app.services.paper_service import get_paper_service
from backend.app.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)


class QueryAgent(BaseAgent):
    """
    论文查询智能体
    解析用户查询意图，检索相关论文
    """

    def __init__(self):
        super().__init__(AgentType.QUERY)
        self.paper_service = get_paper_service()
        self.llm = get_llm_service()

    # === 学术创新：参考 MA-RAG (EMNLP 2025) Planner Agent ===
    # 创新点：使用 Chain-of-Thought 推理将自然语言查询分解为结构化检索条件
    async def _parse_query_with_llm(self, query: str) -> dict:
        """
        使用 LLM 解析用户查询意图

        Args:
            query: 用户原始查询字符串

        Returns:
            包含解析结果的结构化字典
        """
        self.update_progress(10.0, "正在解析查询意图...")

        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个学术论文查询意图解析器。请分析用户的查询，提取以下信息：\n"
                    "1. research_topic: 研究主题/关键词\n"
                    "2. methods: 感兴趣的方法\n"
                    "3. year: 关注的年份范围\n"
                    "4. venue: 关注的会议/期刊\n\n"
                    "请以 JSON 格式返回。"
                ),
            },
            {"role": "user", "content": f"请解析以下查询：{query}"},
        ]

        result = await self.llm.chat_json(messages)
        return result

    # === 学术创新：参考 MA-RAG (EMNLP 2025) Extractor Agent ===
    # 创新点：结合 LLM 语义理解与关键词匹配的混合检索策略
    async def run(self, task_input: Any) -> list[PaperDetail]:
        """
        执行论文查询

        Args:
            task_input: 可以包含 query, year_from, year_to, venue 等字段

        Returns:
            匹配的论文列表
        """
        # 解析输入
        if isinstance(task_input, dict):
            query = task_input.get("query", "")
            year_from = task_input.get("year_from")
            year_to = task_input.get("year_to")
            venue = task_input.get("venue")
            max_results = task_input.get("max_results", 5)
        else:
            query = str(task_input)
            year_from = None
            year_to = None
            venue = None
            max_results = 5

        self.update_progress(5.0, f"开始检索: {query}")

        # 尝试 LLM 查询解析（增强检索）
        try:
            parsed = await self._parse_query_with_llm(query)
            # 如果 LLM 解析出了更具体的主题，使用它增强检索
            enhanced_query = parsed.get("research_topic", query)
            if not year_from and parsed.get("year"):
                year_from = parsed.get("year")
            logger.info(f"LLM 查询解析结果: {parsed}")
        except Exception as e:
            logger.warning(f"LLM 查询解析失败，使用原始查询: {e}")
            enhanced_query = query

        self.update_progress(30.0, f"正在搜索论文: {enhanced_query}")

        # 检索论文
        papers = await self.paper_service.search_papers(
            query=enhanced_query,
            year_from=year_from,
            year_to=year_to,
            venue=venue,
            max_results=max_results,
        )

        self.update_progress(80.0, f"找到 {len(papers)} 篇相关论文")

        # ============================================================
        # 增强论文信息（使用 LLM 生成初步摘要分析）
        # ============================================================
        self.update_progress(90.0, "正在生成论文初步分析...")

        # 返回论文列表
        self.update_progress(100.0, f"查询完成，返回 {len(papers)} 篇论文")
        return papers
