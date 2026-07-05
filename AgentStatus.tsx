import type { AgentProgress } from '../services/api'

const AGENT_INFO: Record<string, { name: string; icon: string; color: string }> = {
  query: { name: 'Query Agent', icon: '🔍', color: 'from-blue-400 to-blue-600' },
  reading: { name: 'Reading Agent', icon: '📖', color: 'from-violet-400 to-violet-600' },
  summary: { name: 'Summary Agent', icon: '📊', color: 'from-emerald-400 to-emerald-600' },
  orchestrator: { name: 'Orchestrator', icon: '🧠', color: 'from-amber-400 to-amber-600' },
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    idle: 'bg-slate-100 text-slate-500',
    pending: 'bg-slate-100 text-slate-500',
    running: 'bg-blue-100 text-blue-700 animate-pulse',
    completed: 'bg-emerald-100 text-emerald-700',
    error: 'bg-red-100 text-red-700',
  }
  const labels: Record<string, string> = {
    idle: '空闲',
    pending: '等待中',
    running: '运行中',
    completed: '已完成',
    error: '出错',
  }
  return (
    <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${styles[status] || styles.idle}`}>
      {status === 'running' && <span className="inline-block w-1.5 h-1.5 bg-blue-500 rounded-full mr-1 animate-ping" />}
      {labels[status] || status}
    </span>
  )
}

export default function AgentStatus({ agents }: { agents: Record<string, AgentProgress> }) {
  const entries = Object.entries(agents)
  if (entries.length === 0) {
    return (
      <div className="text-center py-6 text-slate-400 text-sm">
        暂无智能体状态信息
      </div>
    )
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
      {entries.map(([type, progress]) => {
        const info = AGENT_INFO[type] || { name: type, icon: '🤖', color: 'from-slate-400 to-slate-600' }
        return (
          <div
            key={type}
            className={`relative overflow-hidden rounded-xl border border-slate-200 bg-white p-4 transition hover:shadow-md ${
              progress.status === 'running' ? 'ring-2 ring-blue-300' : ''
            }`}
          >
            {/* 进度条 */}
            <div className={`absolute top-0 left-0 h-1 bg-gradient-to-r ${info.color} transition-all duration-500`}
              style={{ width: `${progress.progress}%` }} />

            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center gap-2">
                <span className="text-lg">{info.icon}</span>
                <span className="text-sm font-semibold text-slate-700">{info.name}</span>
              </div>
              <StatusBadge status={progress.status} />
            </div>

            <p className="text-xs text-slate-500 mt-1 truncate">{progress.message}</p>

            <div className="mt-2 bg-slate-100 rounded-full h-1.5 overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-500 bg-gradient-to-r ${info.color}`}
                style={{ width: `${progress.progress}%` }}
              />
            </div>
            <p className="text-xs text-slate-400 mt-1 text-right">{Math.round(progress.progress)}%</p>
          </div>
        )
      })}
    </div>
  )
}
