"""
API 路由定义
提供 RESTful API 接口供前端调用
"""

from __future__ import annotations

import uuid
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException

from backend.app.models.schemas import (
    QueryRequest,
    QueryResponse,
    TaskStatusResponse,
    ResultResponse,
    PaperDetailResponse,
    PaperListResponse,
    QuestionRequest,
    QuestionResponse,
    HealthResponse,
    TaskStatus,
    AgentType,
    AgentProgress,
    AgentStatus,
)
from backend.app.agents.orchestrator import get_orchestrator
from backend.app.services.llm_service import get_llm_service
from backend.app.services.paper_service import get_paper_service

logger = logging.getLogger(__name__)

router = APIRouter()
orchestrator = get_orchestrator()
llm_service = get_llm_service()
paper_service = get_paper_service()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    return HealthResponse(
        status="ok",
        version="1.0.0",
        llm_mode=llm_service.mode,
    )


@router.post("/query", response_model=QueryResponse)
async def submit_query(request: QueryRequest):
    """
    提交论文查询

    === 学术创新：参考 GraphAgent (EMNLP 2025) Task Planning ===
    创新点：自动生成任务 ID 并调度多智能体工作流
    """
    task_id = f"task-{uuid.uuid4().hex[:8]}"

    # 异步启动 Orchestrator 工作流
    import asyncio

    async def _run_with_error_logging():
        """包装异步任务，确保异常被记录而不是静默吞掉"""
        try:
            logger.info(f"=== 开始执行任务 {task_id}: {request.query} ===")
            await orchestrator.execute_task(
                task_id=task_id,
                query=request.query,
                params={
                    "year_from": request.year_from,
                    "year_to": request.year_to,
                    "venue": request.venue,
                    "max_results": request.max_results,
                },
            )
            logger.info(f"=== 任务 {task_id} 执行完成 ===")
        except asyncio.CancelledError:
            logger.warning(f"任务 {task_id} 被取消")
        except Exception as e:
            logger.exception(f"!!! 任务 {task_id} 执行出错: {e}")
            # 确保任务状态被标记为错误
            try:
                state = await orchestrator.get_task_state(task_id)
                if state:
                    state.update_status(TaskStatus.ERROR)
                    state.error = str(e)
            except Exception:
                pass

    task = asyncio.create_task(_run_with_error_logging())
    # 添加回调确保任何未捕获的错误都被记录
    task.add_done_callback(
        lambda t: logger.error(f"Task {task_id} 异常退出: {t.exception()}") if not t.cancelled() and t.exception() else None
    )

    return QueryResponse(
        task_id=task_id,
        message=f"查询「{request.query}」已提交，智能体正在处理中...",
        status=TaskStatus.PROCESSING,
    )


@router.get("/status/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """获取任务状态及智能体进度"""
    task_state = await orchestrator.get_task_state(task_id)

    if not task_state:
        raise HTTPException(status_code=404, detail=f"任务 {task_id} 不存在")

    # 构建智能体进度
    agents_progress = {}
    for agent_type in [AgentType.QUERY, AgentType.READING, AgentType.SUMMARY]:
        if agent_type.value in task_state.agents:
            agents_progress[agent_type.value] = task_state.agents[agent_type.value]
        else:
            agents_progress[agent_type.value] = AgentProgress(
                agent_type=agent_type,
                status=AgentStatus.PENDING,
                message="等待中",
            )

    return TaskStatusResponse(
        task_id=task_state.task_id,
        status=task_state.status,
        agents=agents_progress,
        created_at=task_state.created_at,
        updated_at=task_state.updated_at,
        query=task_state.query,
    )


@router.get("/result/{task_id}", response_model=ResultResponse)
async def get_task_result(task_id: str):
    """获取完整结果（论文列表 + 摘要）"""
    task_state = await orchestrator.get_task_state(task_id)

    if not task_state:
        raise HTTPException(status_code=404, detail=f"任务 {task_id} 不存在")

    return ResultResponse(
        task_id=task_state.task_id,
        status=task_state.status,
        query=task_state.query,
        papers=task_state.papers,
        summary=task_state.summary,
    )


@router.get("/paper/{paper_id}", response_model=PaperDetailResponse)
async def get_paper_detail(paper_id: str):
    """获取单篇论文详情"""
    paper = await paper_service.get_paper_detail(paper_id)

    if not paper:
        raise HTTPException(status_code=404, detail=f"论文 {paper_id} 不存在")

    return PaperDetailResponse(paper=paper)


@router.get("/papers", response_model=PaperListResponse)
async def list_papers():
    """获取所有示例论文列表"""
    papers = list(paper_service.sample_papers.values())
    return PaperListResponse(papers=papers, total=len(papers))


@router.post("/paper/{paper_id}/ask", response_model=QuestionResponse)
async def ask_paper_question(paper_id: str, request: QuestionRequest):
    """
    对单篇论文进行互动式提问

    === 学术创新：参考 DocAgent (EMNLP 2025) Interactive Reading ===
    创新点：支持对论文特定方面进行深入追问，获得智能回答
    """
    # 尝试从 orchestrator 的任务中查找论文
    paper = await paper_service.get_paper_detail(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"论文 {paper_id} 不存在")

    try:
        from backend.app.agents.reading_agent import ReadingAgent
        agent = ReadingAgent()
        answer = await agent.answer_question(paper, request.question)
        return QuestionResponse(
            paper_id=paper_id,
            question=request.question,
            answer=answer,
        )
    except Exception as e:
        logger.exception(f"问答处理失败: {e}")
        # 兜底回答
        return QuestionResponse(
            paper_id=paper_id,
            question=request.question,
            answer="抱歉，暂时无法回答您的问题。请稍后再试或尝试换个问题。",
        )
