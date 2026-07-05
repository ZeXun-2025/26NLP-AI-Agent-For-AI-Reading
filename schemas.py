"""
Pydantic 数据模型
定义 API 请求/响应、论文、智能体状态等数据结构
"""

from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class AgentType(str, Enum):
    """智能体类型枚举"""
    QUERY = "query"
    READING = "reading"
    SUMMARY = "summary"
    ORCHESTRATOR = "orchestrator"


class AgentStatus(str, Enum):
    """智能体状态枚举"""
    IDLE = "idle"
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


class AgentProgress(BaseModel):
    """智能体进度信息"""
    agent_type: AgentType
    status: AgentStatus = AgentStatus.IDLE
    progress: float = 0.0  # 0~100
    message: str = ""
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class QueryRequest(BaseModel):
    """查询请求模型"""
    query: str = Field(..., min_length=1, max_length=500, description="论文查询关键词/主题")
    year_from: Optional[int] = Field(None, ge=1900, le=2030)
    year_to: Optional[int] = Field(None, ge=1900, le=2030)
    venue: Optional[str] = Field(None, max_length=100)
    max_results: int = Field(default=5, ge=1, le=50, description="返回论文数量上限")


class PaperAuthor(BaseModel):
    """论文作者"""
    name: str
    affiliation: Optional[str] = None


class PaperDetail(BaseModel):
    """单篇论文详细信息"""
    paper_id: str
    title: str
    authors: list[PaperAuthor] = []
    abstract: str = ""
    venue: str = ""
    year: int = 2025
    keywords: list[str] = []
    pdf_url: Optional[str] = None
    arxiv_id: Optional[str] = None
    citation_count: int = 0

    # 深入分析字段（由 Reading Agent 生成）
    motivation: str = ""
    method: str = ""
    experiments: str = ""
    conclusion: str = ""
    innovation_points: list[str] = []


class PaperSummary(BaseModel):
    """论文对比摘要条目"""
    paper_id: str
    title: str
    task: str = "未指定"
    method_category: str = "未指定"
    dataset: str = "未指定"
    metric: str = "未指定"
    key_result: str = "-"
    strength: str = "-"
    weakness: str = "-"


class ComprehensiveSummary(BaseModel):
    """综合摘要报告"""
    overview: str = ""
    comparison_table: list[PaperSummary] = []
    key_trends: list[str] = []
    future_directions: list[str] = []


class QueryResponse(BaseModel):
    """提交查询后的响应"""
    task_id: str
    message: str = "任务已提交"
    status: TaskStatus = TaskStatus.PENDING


class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str
    status: TaskStatus
    agents: dict[str, AgentProgress] = {}
    created_at: datetime
    updated_at: datetime
    query: str = ""


class PaperListResponse(BaseModel):
    """论文列表响应"""
    papers: list[PaperDetail] = []
    total: int = 0


class PaperDetailResponse(BaseModel):
    """单篇论文详情响应"""
    paper: PaperDetail


class ResultResponse(BaseModel):
    """完整结果响应"""
    task_id: str
    status: TaskStatus
    query: str
    papers: list[PaperDetail] = []
    summary: Optional[ComprehensiveSummary] = None


class QuestionRequest(BaseModel):
    """向论文提问的请求"""
    question: str = Field(..., min_length=1, max_length=500, description="对论文的提问")


class QuestionResponse(BaseModel):
    """问答响应"""
    paper_id: str
    question: str
    answer: str


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = "ok"
    version: str = "1.0.0"
    llm_mode: str = ""
