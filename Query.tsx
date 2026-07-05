import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { submitQuery } from '../services/api'

interface QueryProps {
  onQuerySubmit: (taskId: string, query: string) => void
}

const VENUES = [
  { value: '', label: '全部会议' },
  { value: 'EMNLP', label: 'EMNLP' },
  { value: 'ACL', label: 'ACL' },
  { value: 'NeurIPS', label: 'NeurIPS' },
  { value: 'ICML', label: 'ICML' },
  { value: 'ICLR', label: 'ICLR' },
]

const QUERY_SUGGESTIONS = [
  'Multi-Agent RAG',
  'Chain-of-Thought Reasoning',
  'Efficient Fine-Tuning LLM',
  'Graph Neural Network for NLP',
  'Large Language Model Survey',
]

export default function Query({ onQuerySubmit }: QueryProps) {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [yearFrom, setYearFrom] = useState('')
  const [yearTo, setYearTo] = useState('')
  const [venue, setVenue] = useState('')
  const [maxResults, setMaxResults] = useState('5')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim()) {
      setError('请输入查询关键词')
      return
    }

    setSubmitting(true)
    setError('')

    try {
      const result = await submitQuery(
        query.trim(),
        yearFrom ? parseInt(yearFrom) : undefined,
        yearTo ? parseInt(yearTo) : undefined,
        venue,
        maxResults ? parseInt(maxResults) : 5
      )
      onQuerySubmit(result.task_id, query.trim())
      navigate(`/result?task_id=${result.task_id}`)
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : '提交失败，请检查后端服务'
      setError(msg)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-800">🔍 论文查询</h1>
        <p className="text-slate-500 mt-1">输入研究主题或关键词，智能体将自动检索、阅读并生成摘要报告</p>
      </div>

      {/* 查询表单 */}
      <form onSubmit={handleSubmit} className="bg-white rounded-xl border border-slate-200 p-6 space-y-5">
        {/* 查询输入 */}
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">
            论文主题 / 关键词
          </label>
          <div className="relative">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="例如: Multi-Agent RAG, Chain-of-Thought..."
              className="w-full px-4 py-3 pr-12 rounded-xl border border-slate-200 focus:border-blue-400 focus:ring-2 focus:ring-blue-100 outline-none transition text-slate-700 placeholder-slate-400"
              disabled={submitting}
            />
            <kbd className="absolute right-3 top-1/2 -translate-y-1/2 px-2 py-0.5 text-xs text-slate-400 bg-slate-100 rounded hidden sm:inline">
              Enter
            </kbd>
          </div>
        </div>

        {/* 快速建议 */}
        <div>
          <label className="block text-sm text-slate-500 mb-2">快速选择</label>
          <div className="flex flex-wrap gap-2">
            {QUERY_SUGGESTIONS.map((suggestion) => (
              <button
                key={suggestion}
                type="button"
                onClick={() => setQuery(suggestion)}
                className={`px-3 py-1.5 text-xs font-medium rounded-full border transition ${
                  query === suggestion
                    ? 'bg-blue-50 border-blue-300 text-blue-700'
                    : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                }`}
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>

        {/* 过滤条件 */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">起始年份</label>
            <input
              type="number"
              value={yearFrom}
              onChange={(e) => setYearFrom(e.target.value)}
              placeholder="如 2020"
              min={1900}
              max={2030}
              className="w-full px-3 py-2.5 rounded-lg border border-slate-200 focus:border-blue-400 focus:ring-2 focus:ring-blue-100 outline-none transition text-slate-700"
              disabled={submitting}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">结束年份</label>
            <input
              type="number"
              value={yearTo}
              onChange={(e) => setYearTo(e.target.value)}
              placeholder="如 2025"
              min={1900}
              max={2030}
              className="w-full px-3 py-2.5 rounded-lg border border-slate-200 focus:border-blue-400 focus:ring-2 focus:ring-blue-100 outline-none transition text-slate-700"
              disabled={submitting}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">会议筛选</label>
            <select
              value={venue}
              onChange={(e) => setVenue(e.target.value)}
              className="w-full px-3 py-2.5 rounded-lg border border-slate-200 focus:border-blue-400 focus:ring-2 focus:ring-blue-100 outline-none transition text-slate-700 bg-white"
              disabled={submitting}
            >
              {VENUES.map((v) => (
                <option key={v.value} value={v.value}>{v.label}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">结果数量</label>
            <input
              type="number"
              value={maxResults}
              onChange={(e) => setMaxResults(e.target.value)}
              placeholder="5"
              min={1}
              max={50}
              className="w-full px-3 py-2.5 rounded-lg border border-slate-200 focus:border-blue-400 focus:ring-2 focus:ring-blue-100 outline-none transition text-slate-700"
              disabled={submitting}
            />
          </div>
        </div>

        {/* 错误提示 */}
        {error && (
          <div className="px-4 py-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-600">
            ❌ {error}
          </div>
        )}

        {/* 提交按钮 */}
        <button
          type="submit"
          disabled={submitting}
          className="w-full py-3.5 bg-gradient-to-r from-blue-600 to-violet-600 text-white font-semibold rounded-xl shadow-lg shadow-blue-200 hover:shadow-xl hover:shadow-blue-300 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2"
        >
          {submitting ? (
            <>
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              智能体正在处理中...
            </>
          ) : (
            <>
              <span>🚀</span> 提交查询
            </>
          )}
        </button>
      </form>

      {/* 工作流说明 */}
      <div className="mt-8 bg-white rounded-xl border border-slate-200 p-6">
        <h3 className="text-base font-semibold text-slate-700 mb-4">🤖 智能体工作流</h3>
        <div className="flex items-center justify-between">
          {[
            { step: '1', name: 'Query Agent', icon: '🔍', desc: '检索论文' },
            { step: '2', name: 'Reading Agent', icon: '📖', desc: '深度阅读' },
            { step: '3', name: 'Summary Agent', icon: '📊', desc: '生成摘要' },
          ].map((item, i) => (
            <div key={item.step} className="flex items-center gap-3">
              <div className="flex flex-col items-center">
                <div className="w-14 h-14 rounded-xl bg-gradient-to-br from-blue-50 to-violet-50 border border-blue-100 flex items-center justify-center text-xl">
                  {item.icon}
                </div>
                <p className="text-xs font-medium text-slate-600 mt-1.5">{item.name}</p>
                <p className="text-xs text-slate-400">{item.desc}</p>
              </div>
              {i < 2 && (
                <div className="hidden sm:block text-slate-300 text-2xl mx-4">→</div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
