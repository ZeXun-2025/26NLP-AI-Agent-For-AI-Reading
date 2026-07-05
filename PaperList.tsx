import { useState } from 'react'
import type { PaperDetail } from '../services/api'
import { askPaperQuestion } from '../services/api'

interface PaperListProps {
  papers: PaperDetail[]
}

function PaperCard({ paper }: { paper: PaperDetail }) {
  const [expanded, setExpanded] = useState(false)
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [qaLoading, setQaLoading] = useState(false)
  const [qaError, setQaError] = useState('')

  const handleAsk = async () => {
    if (!question.trim()) return
    setQaLoading(true)
    setQaError('')
    setAnswer('')
    try {
      const res = await askPaperQuestion(paper.paper_id, question.trim())
      setAnswer(res.answer)
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : '请求失败'
      setQaError(msg)
    } finally {
      setQaLoading(false)
    }
  }

  const suggestQuestions = [
    '这篇论文的核心创新是什么？',
    '用了什么方法 / 数据集？',
    '主要结论是什么？',
    '有什么局限性？',
  ]

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden transition hover:shadow-md">
      {/* 头部 */}
      <div className="p-4 sm:p-5">
        <div className="flex items-start justify-between gap-3">
          <div className="flex-1 min-w-0">
            <h3 className="text-base sm:text-lg font-semibold text-slate-800 leading-snug">
              {paper.title}
            </h3>
            <p className="text-sm text-slate-500 mt-1.5">
              {paper.authors?.map(a => a.name).join(', ')} • {paper.venue} {paper.year}
            </p>
          </div>
          <div className="flex items-center gap-1.5 flex-shrink-0">
            {paper.arxiv_id && (
              <span className="px-2 py-0.5 bg-orange-50 text-orange-600 text-xs rounded-full font-medium">
                arXiv
              </span>
            )}
            <span className="px-2 py-0.5 bg-blue-50 text-blue-600 text-xs rounded-full font-medium">
              引用 {paper.citation_count}
            </span>
          </div>
        </div>

        {/* 关键词 */}
        <div className="flex flex-wrap gap-1.5 mt-3">
          {paper.keywords?.map((kw, i) => (
            <span key={i} className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs rounded-full">
              {kw}
            </span>
          ))}
        </div>

        {/* 摘要 */}
        <p className="text-sm text-slate-600 mt-3 line-clamp-2">{paper.abstract}</p>
      </div>

      {/* 展开/折叠按钮 */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full px-5 py-2.5 text-sm font-medium text-blue-600 hover:bg-blue-50 transition border-t border-slate-100 flex items-center justify-center gap-1"
      >
        {expanded ? '收起详情' : '查看深度分析'}
        <svg className={`w-4 h-4 transition ${expanded ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {/* 深度分析内容 */}
      {expanded && (
        <div className="px-5 pb-5 space-y-4 border-t border-slate-100 bg-slate-50/50">
          {paper.motivation && (
            <div className="pt-4">
              <h4 className="text-sm font-semibold text-slate-700 mb-1">🎯 动机</h4>
              <p className="text-sm text-slate-600">{paper.motivation}</p>
            </div>
          )}
          {paper.method && (
            <div>
              <h4 className="text-sm font-semibold text-slate-700 mb-1">⚙️ 方法</h4>
              <p className="text-sm text-slate-600">{paper.method}</p>
            </div>
          )}
          {paper.experiments && (
            <div>
              <h4 className="text-sm font-semibold text-slate-700 mb-1">📊 实验</h4>
              <p className="text-sm text-slate-600">{paper.experiments}</p>
            </div>
          )}
          {paper.conclusion && (
            <div>
              <h4 className="text-sm font-semibold text-slate-700 mb-1">📝 结论</h4>
              <p className="text-sm text-slate-600">{paper.conclusion}</p>
            </div>
          )}
          {paper.innovation_points && paper.innovation_points.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-slate-700 mb-1">💡 创新点</h4>
              <ul className="list-disc list-inside space-y-1">
                {paper.innovation_points.map((point, i) => (
                  <li key={i} className="text-sm text-slate-600">{point}</li>
                ))}
              </ul>
            </div>
          )}

          {/* ===== 交互问答区域 ===== */}
          <div className="border-t border-slate-200 pt-4 mt-2">
            <h4 className="text-sm font-semibold text-slate-700 mb-2 flex items-center gap-1.5">
              <span>💬</span> 对论文提问
            </h4>

            {/* 快捷问题 */}
            <div className="flex flex-wrap gap-1.5 mb-3">
              {suggestQuestions.map((sq, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => {
                    setQuestion(sq)
                    // 如果已有答案，先清除方便再次提问
                    setAnswer('')
                    setQaError('')
                  }}
                  className="px-2 py-1 text-xs rounded-full border border-violet-200 text-violet-600 hover:bg-violet-50 transition"
                >
                  {sq}
                </button>
              ))}
            </div>

            {/* 输入框 + 发送按钮 */}
            <div className="flex gap-2">
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter' && !qaLoading) handleAsk() }}
                placeholder="输入你的问题..."
                className="flex-1 px-3 py-2 text-sm rounded-lg border border-slate-200 focus:border-violet-400 focus:ring-2 focus:ring-violet-100 outline-none transition"
                disabled={qaLoading}
              />
              <button
                onClick={handleAsk}
                disabled={qaLoading || !question.trim()}
                className="px-4 py-2 text-sm font-medium rounded-lg bg-violet-600 text-white hover:bg-violet-700 disabled:opacity-40 disabled:cursor-not-allowed transition flex items-center gap-1.5"
              >
                {qaLoading ? (
                  <>
                    <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    思考中...
                  </>
                ) : (
                  '提问'
                )}
              </button>
            </div>

            {/* 回答展示 */}
            {qaLoading && (
              <div className="mt-3 p-3 rounded-lg bg-white border border-slate-200 animate-pulse">
                <div className="h-3 bg-slate-200 rounded w-3/4 mb-2" />
                <div className="h-3 bg-slate-200 rounded w-1/2" />
              </div>
            )}
            {answer && !qaLoading && (
              <div className="mt-3 p-3 rounded-lg bg-white border border-violet-100">
                <p className="text-xs text-violet-500 font-medium mb-1.5">🤖 Reading Agent 的回答</p>
                <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">{answer}</p>
              </div>
            )}
            {qaError && (
              <div className="mt-3 p-3 rounded-lg bg-red-50 border border-red-200">
                <p className="text-sm text-red-600">❌ {qaError}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function PaperCardSkeleton() {
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 animate-pulse">
      <div className="h-5 bg-slate-200 rounded w-3/4 mb-3" />
      <div className="h-4 bg-slate-200 rounded w-1/2 mb-3" />
      <div className="flex gap-2 mb-3">
        <div className="h-5 bg-slate-200 rounded-full w-16" />
        <div className="h-5 bg-slate-200 rounded-full w-20" />
      </div>
      <div className="space-y-2">
        <div className="h-3 bg-slate-200 rounded w-full" />
        <div className="h-3 bg-slate-200 rounded w-5/6" />
      </div>
    </div>
  )
}

export default function PaperList({ papers }: PaperListProps) {
  if (papers.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-slate-400 text-lg">暂无论文数据</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-700">
          论文列表
          <span className="ml-2 text-sm font-normal text-slate-400">共 {papers.length} 篇</span>
        </h2>
      </div>
      <div className="space-y-3">
        {papers.map((paper) => (
          <PaperCard key={paper.paper_id} paper={paper} />
        ))}
      </div>
    </div>
  )
}

export { PaperCardSkeleton }
