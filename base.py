"""
智能体基类
定义所有智能体的通用接口和生命周期
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from abc import ABC, abstractmethod
from typing import Optional, Any

from backend.app.models.schemas import AgentType, AgentStatus, AgentProgress

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    智能体抽象基类
    所有具体智能体必须继承此类并实现 run 方法

    === 学术创新：参考 GraphAgent (EMNLP 2025) 的任务解耦设计 ===
    创新点：每个智能体具有独立的状态管理和生命周期，支持并行执行
    """

    def __init__(self, agent_type: AgentType):
        self.agent_type = agent_type
        self._progress = AgentProgress(
            agent_type=agent_type,
            status=AgentStatus.IDLE,
            progress=0.0,
            message="就绪",
        )
        self._task_id: Optional[str] = None
        self._cancel_event = asyncio.Event()

    @property
    def progress(self) -> AgentProgress:
        """获取当前进度"""
        return self._progress

    def update_progress(self, progress: float, message: str, status: Optional[AgentStatus] = None):
        """更新进度信息"""
        self._progress.progress = min(progress, 100.0)
        self._progress.message = message
        if status:
            self._progress.status = status
        logger.info(f"[{self.agent_type.value}] {message} ({progress:.0f}%)")

    @abstractmethod
    async def run(self, task_input: Any) -> Any:
        """
        执行智能体任务
        子类必须实现此方法

        Args:
            task_input: 任务输入（由 Orchestrator 传递）

        Returns:
            任务执行结果
        """
        pass

    async def start(self, task_id: str, task_input: Any) -> Any:
        """
        启动智能体（统一入口）
        管理状态转换与生命周期

        Args:
            task_id: 关联的任务 ID
            task_input: 任务输入

        Returns:
            任务执行结果
        """
        self._task_id = task_id
        self._progress.started_at = datetime.now()
        self.update_progress(0.0, "任务开始", AgentStatus.RUNNING)

        try:
            result = await self.run(task_input)
            self.update_progress(100.0, "任务完成", AgentStatus.COMPLETED)
            self._progress.completed_at = datetime.now()
            return result
        except asyncio.CancelledError:
            self.update_progress(0.0, "任务已取消", AgentStatus.IDLE)
            raise
        except Exception as e:
            logger.exception(f"[{self.agent_type.value}] 任务执行出错")
            self.update_progress(0.0, f"错误: {str(e)}", AgentStatus.ERROR)
            raise

    def cancel(self):
        """取消任务"""
        self._cancel_event.set()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(type={self.agent_type.value}, status={self._progress.status.value})"
