import { useEffect, useState, useRef, useCallback } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { getTaskStatus, getTaskResult, type TaskStatus, type ResultResponse } from '../services/api'
import AgentStatus from '../components/AgentStatus'
import PaperList, { PaperCardSkeleton } from '../components/PaperList'
import SummaryTable from '../components/SummaryTable'

type Phase = 'submitting' | 'processing' | 'completed' | 'error'

export default function Result() {
  const [searchParams] = useSearchParams()
  const taskId = searchParams.get('task_id')
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const [phase, setPhase] = useState<Phase>('submitting')
  const [status, setStatus] = useState<TaskStatus | null>(null)
  const [result, setResult] = useState<ResultResponse | null>(null)
  const [error, setError] = useState('')

  const stopPolling = useCallback(() => {
    if (pollingRef.current) {
      clearInterval(pollingRef.current)
      pollingRef.current = null
    }
  }, [])

  const fetchResult = useCallback(async (tid: string) => {
    try {
      const res = await getTaskResult(tid)
      setResult(res)
      if (res.status === 'completed') {
        setPhase('completed')
        stopPolling()
      } else if (res.status === 'error') {
        setPhase('error')
        setError('任务执行出错')
        stopPolling()
      }
    } catch {
      // 任务可能还未完成，状态轮询会处理
    }
  }, [stopPolling])

  useEffect(() => {
    if (!taskId) return

    let mounted = true

    const pollStatus = async () => {
      try {
        const s = await getTaskStatus(taskId)
        if (!mounted) return
        setStatus(s)
        setPhase('processing')

        // 如果完成或出错，停止轮询并获取结果
        if (s.status === 'completed' || s.status === 'error') {
          stopPolling()
          await fetchResult(taskId)
        }
      } catch (err: unknown) {
        if (!mounted) return
        const msg = err instanceof Error ? err.message : '获取状态失败'
        setError(msg)
      }
    }

    // 立即执行一次
    pollStatus()
    // 每 2 秒轮询
    pollingRef.current = setInterval(pollStatus, 2000)

    return () => {
      mounted = false
      stopPolling()
    }
  }, [taskId, stopPolling, fetchResult])

  // 如果没传 task_id
  if (!taskId) {
    return (
      <div className="text-center py-20">
        <p className="text-slate-400 text-lg mb-4">未指定任务 ID</p>
        <Link to="/query" className="text-blue-600 hover:underline">返回查询页</Link>
      </div>
    )
  }

  // 提交中（首次加载）
  if (phase === 'submitting' && !status) {
    return (
      <div className="max-w-4xl mx-auto text-center py-20">
        <div className="animate-spin w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full mx-auto mb-4" />
        <p className="text-slate-500">正在提交任务...</p>
      </div>
    )
  }

  // 错误状态
  if (phase === 'error') {
    return (
      <div className="max-w-4xl mx-auto text-center py-20">
        <div className="text-6xl mb-4">😅</div>
        <p className="text-lg text-red-600 mb-2">任务处理出错</p>
        <p className="text-slate-500 text-sm mb-6">{error}</p>
        <Link to="/query" className="text-blue-600 hover:underline">重新查询</Link>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">📊 查询结果</h1>
          <p className="text-sm text-slate-500 mt-1">
            任务: {status?.query || ''}
            <span className="ml-2 text-xs text-slate-400">ID: {taskId}</span>
          </p>
        </div>
        <Link
          to="/query"
          className="px-4 py-2 text-sm font-medium text-blue-600 bg-blue-50 rounded-lg hover:bg-blue-100 transition"
        >
          新查询
        </Link>
      </div>

      {/* 进度总览 */}
      {phase === 'processing' && (
        <div className="bg-white rounded-xl border border-slate-200 p-5">
          <div className="flex items-center gap-3 mb-4">
            <div className="animate-spin w-5 h-5 border-2 border-blue-200 border-t-blue-600 rounded-full" />
            <span className="text-sm font-medium text-slate-700">智能体正在处理中...</span>
          </div>
          {/* 总体进度条 */}
          <div className="bg-slate-100 rounded-full h-2 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-blue-500 to-violet-500 rounded-full transition-all duration-500"
              style={{
                width: `${status?.agents ? (
                  Object.values(status.agents).reduce((sum, a) => sum + a.progress, 0) /
                  Math.max(Object.keys(status.agents).length, 1)
                ) : 0}%`
              }}
            />
          </div>
        </div>
      )}

      {/* 智能体监控面板 */}
      {status?.agents && (
        <section>
          <h2 className="text-lg font-semibold text-slate-700 mb-3">🤖 智能体状态</h2>
          <AgentStatus agents={status.agents} />
        </section>
      )}

      {/* 结果展示 */}
      {result && (
        <>
          {/* 论文列表 */}
          {result.papers.length > 0 && (
            <section>
              <PaperList papers={result.papers} />
            </section>
          )}

          {/* 综合摘要 */}
          {result.summary && (
            <section>
              <SummaryTable summary={result.summary} />
            </section>
          )}

          {/* 加载中占位 */}
          {phase === 'processing' && result.papers.length === 0 && (
            <div className="space-y-4">
              <PaperCardSkeleton />
              <PaperCardSkeleton />
              <PaperCardSkeleton />
            </div>
          )}
        </>
      )}

      {/* 处理中状态提示 */}
      {phase === 'processing' && result?.papers.length === 0 && (
        <div className="text-center py-8">
          <p className="text-slate-400">等待智能体返回结果...</p>
          <p className="text-xs text-slate-300 mt-1">系统正在检索和阅读论文，请稍候</p>
        </div>
      )}

      {/* 完成状态 */}
      {phase === 'completed' && (
        <div className="bg-gradient-to-r from-emerald-50 to-green-50 rounded-xl border border-emerald-200 p-5 text-center">
          <p className="text-emerald-700 font-medium">✅ 所有智能体任务已完成</p>
          <p className="text-emerald-600 text-sm mt-1">
            共分析 {result?.papers.length || 0} 篇论文，已生成综合摘要报告
          </p>
        </div>
      )}
    </div>
  )
}
