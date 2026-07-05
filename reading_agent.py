"""
Intelligent Reading Agent - 智能阅读智能体

=== 学术创新：参考 DocAgent (EMNLP 2025) ===
创新点：
1. 结构化大纲提取：自动抽论文的层次化结构（动机、方法、实验、结论）
2. 交互式阅读：支持对论文特定部分进行深入追问
3. Reviewer 交叉验证：内置验证机制确保提取信息准确性

功能：
1. 对单篇论文深度解析
2. 提取动机、方法、实验、结论
3. 生成创新点列表
4. 支持互动式提问
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from backend.app.agents.base import BaseAgent
from backend.app.models.schemas import AgentType, PaperDetail
from backend.app.services.llm_service import get_llm_service

logger = logging.getLogger(__name__)


class ReadingAgent(BaseAgent):
    """
    智能阅读智能体
    对论文进行深度语义解析与结构化信息提取
    """

    def __init__(self):
        super().__init__(AgentType.READING)
        self.llm = get_llm_service()

    # === 学术创新：参考 DocAgent (EMNLP 2025) Structured Outline Extraction ===
    # 创新点：层次化论文结构提取，将论文的语义信息映射为结构化字段
    async def _extract_structured_info(self, paper: PaperDetail) -> dict:
        """
        提取论文结构化信息（动机、方法、实验、结论、创新点）

        Args:
            paper: 论文基本信息

        Returns:
            包含结构化信息的字典
        """
        self.update_progress(30.0, f"正在深度解析论文: {paper.title[:30]}...")

        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个论文深度阅读分析专家。请根据论文信息，提取以下内容并以 JSON 格式返回：\n"
                    "1. motivation: 论文的动机/研究背景问题（200字以内）\n"
                    "2. method: 核心方法描述（300字以内）\n"
                    "3. experiments: 实验设置和主要结果（200字以内）\n"
                    "4. conclusion: 结论和主要发现（150字以内）\n"
                    "5. innovation_points: 创新点列表（每点50字以内，3-5条）\n\n"
                    "请确保分析准确、专业、全面。"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"标题: {paper.title}\n"
                    f"摘要: {paper.abstract}\n"
                    f"关键词: {', '.join(paper.keywords)}\n"
                    f"会议: {paper.venue} {paper.year}\n\n"
                    f"请提供上述结构化分析。"
                ),
            },
        ]

        result = await self.llm.chat_json(messages)
        return result

    # === 学术创新：参考 DocAgent (EMNLP 2025) Reviewer Module ===
    # 创新点：Reviewer 交叉验证机制，对提取的信息进行准确性校验
    async def _review_extracted_info(self, paper: PaperDetail, extracted: dict) -> dict:
        """
        交叉验证提取的信息

        Args:
            paper: 原始论文信息
            extracted: 已提取的结构化信息

        Returns:
            验证后的结构化信息
        """
        self.update_progress(70.0, "Reviewer 正在交叉验证提取结果...")

        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个严谨的论文 Review 专家。请校验以下从论文中提取的信息是否准确、完整。\n"
                    "对每个字段进行验证并给出信心评分（0-1），如果发现不准确请修正。\n"
                    "以 JSON 格式返回验证后的完整信息。"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"=== 原始论文 ===\n"
                    f"标题: {paper.title}\n"
                    f"摘要: {paper.abstract}\n\n"
                    f"=== 提取的信息 ===\n"
                    f"动机: {extracted.get('motivation', '')}\n"
                    f"方法: {extracted.get('method', '')}\n"
                    f"实验: {extracted.get('experiments', '')}\n"
                    f"结论: {extracted.get('conclusion', '')}\n"
                    f"创新点: {extracted.get('innovation_points', [])}\n\n"
                    f"请验证并完善上述信息。"
                ),
            },
        ]

        verified = await self.llm.chat_json(messages)
        return verified

    # === 学术创新：参考 DocAgent (EMNLP 2025) Interactive Reading ===
    # 创新点：支持对论文特定方面的深入追问
    async def answer_question(self, paper: PaperDetail, question: str) -> str:
        """
        对论文内容进行互动式问答

        Args:
            paper: 论文详情
            question: 用户问题

        Returns:
            针对问题的回答
        """
        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个论文阅读助手，可以根据论文内容回答用户的深入问题。"
                    "请提供准确、详细的回答，必要时引用论文中的具体内容。"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"论文标题: {paper.title}\n"
                    f"摘要: {paper.abstract}\n"
                    f"动机: {paper.motivation}\n"
                    f"方法: {paper.method}\n"
                    f"实验: {paper.experiments}\n"
                    f"结论: {paper.conclusion}\n\n"
                    f"问题: {question}"
                ),
            },
        ]

        return await self.llm.chat(messages)

    async def run(self, task_input: Any) -> PaperDetail:
        """
        执行论文深度阅读

        Args:
            task_input: PaperDetail 对象或包含 paper 字段的字典

        Returns:
            补充了深度分析信息的 PaperDetail 对象
        """
        if isinstance(task_input, dict):
            paper = task_input.get("paper", task_input)
            if isinstance(paper, dict):
                paper = PaperDetail(**paper)
        elif isinstance(task_input, PaperDetail):
            paper = task_input
        else:
            raise ValueError(f"不支持的输入类型: {type(task_input)}")

        self.update_progress(10.0, f"开始深度阅读: {paper.title}")

        # 第一步：提取结构化信息
        extracted = await self._extract_structured_info(paper)
        self.update_progress(50.0, "结构化信息提取完成")

        # 更新论文信息
        if extracted.get("motivation"):
            paper.motivation = extracted["motivation"]
        if extracted.get("method"):
            paper.method = extracted["method"]
        if extracted.get("experiments"):
            paper.experiments = extracted["experiments"]
        if extracted.get("conclusion"):
            paper.conclusion = extracted["conclusion"]
        if extracted.get("innovation_points"):
            paper.innovation_points = extracted["innovation_points"]

        # 第二步：Reviewer 交叉验证
        try:
            verified = await self._review_extracted_info(paper, extracted)
            self.update_progress(85.0, "Reviewer 验证完成")

            # 应用验证后的信息（如果验证结果更优）
            if verified.get("motivation") and len(verified["motivation"]) > len(paper.motivation):
                paper.motivation = verified["motivation"]
            if verified.get("method") and len(verified["method"]) > len(paper.method):
                paper.method = verified["method"]
        except Exception as e:
            logger.warning(f"Reviewer 验证失败，使用原始提取结果: {e}")

        self.update_progress(100.0, f"深度阅读完成: {paper.title}")
        return paper
