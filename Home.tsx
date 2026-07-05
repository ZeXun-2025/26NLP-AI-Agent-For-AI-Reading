import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { healthCheck } from '../services/api'

export default function Home() {
  const [backendStatus, setBackendStatus] = useState<'checking' | 'online' | 'offline'>('checking')

  useEffect(() => {
    healthCheck()
      .then(() => setBackendStatus('online'))
      .catch(() => setBackendStatus('offline'))
  }, [])

  return (
    <div className="max-w-4xl mx-auto">
      {/* Hero 区域 */}
      <div className="text-center py-12 md:py-20">
        <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-500 to-violet-600 text-white text-4xl mb-6 shadow-lg shadow-blue-200">
          🤖
        </div>
        <h1 className="text-4xl md:text-5xl font-bold text-slate-800 mb-4">
          AI Agent For
          <span className="bg-gradient-to-r from-blue-600 to-violet-600 bg-clip-text text-transparent"> AI Reading</span>
        </h1>
        <p className="text-lg text-slate-500 max-w-2xl mx-auto mb-8">
          基于多智能体协作的学术论文阅读助手 —— 集成 Query、Reading、Summary 三大智能体，
          自动检索、深度阅读、交叉验证、生成对比摘要，让科研文献阅读更加高效。
        </p>

        <div className="flex items-center justify-center gap-4">
          <Link
            to="/query"
            className="inline-flex items-center gap-2 px-8 py-3.5 bg-gradient-to-r from-blue-600 to-violet-600 text-white font-semibold rounded-xl shadow-lg shadow-blue-200 hover:shadow-xl hover:shadow-blue-300 hover:scale-105 transition-all"
          >
            <span>🚀</span> 开始查询论文
          </Link>
          <div className={`flex items-center gap-2 px-4 py-3 rounded-xl text-sm font-medium ${
            backendStatus === 'online' ? 'bg-emerald-50 text-emerald-700' :
            backendStatus === 'offline' ? 'bg-red-50 text-red-700' :
            'bg-slate-50 text-slate-500'
          }`}>
            <span className={`w-2 h-2 rounded-full ${
              backendStatus === 'online' ? 'bg-emerald-500' :
              backendStatus === 'offline' ? 'bg-red-500' :
              'bg-slate-300 animate-pulse'
            }`} />
            {backendStatus === 'online' ? '后端已连接' :
             backendStatus === 'offline' ? '后端未连接' :
             '检查后端中...'}
          </div>
        </div>
      </div>

      {/* 核心功能 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
        <div className="bg-white rounded-xl border border-slate-200 p-6 hover:shadow-lg transition">
          <div className="w-12 h-12 rounded-xl bg-blue-50 flex items-center justify-center text-2xl mb-4">
            🔍
          </div>
          <h3 className="text-lg font-semibold text-slate-800 mb-2">Query Agent</h3>
          <p className="text-sm text-slate-500">解析查询意图，检索相关学术论文</p>
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="text-xs px-2 py-0.5 bg-blue-50 text-blue-600 rounded-full">MA-RAG Planner</span>
            <span className="text-xs px-2 py-0.5 bg-blue-50 text-blue-600 rounded-full">意图分解</span>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 hover:shadow-lg transition">
          <div className="w-12 h-12 rounded-xl bg-violet-50 flex items-center justify-center text-2xl mb-4">
            📖
          </div>
          <h3 className="text-lg font-semibold text-slate-800 mb-2">Reading Agent</h3>
          <p className="text-sm text-slate-500">深度解析论文，提取创新点，交叉验证</p>
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="text-xs px-2 py-0.5 bg-violet-50 text-violet-600 rounded-full">DocAgent</span>
            <span className="text-xs px-2 py-0.5 bg-violet-50 text-violet-600 rounded-full">Reviewer</span>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 hover:shadow-lg transition">
          <div className="w-12 h-12 rounded-xl bg-emerald-50 flex items-center justify-center text-2xl mb-4">
            📊
          </div>
          <h3 className="text-lg font-semibold text-slate-800 mb-2">Summary Agent</h3>
          <p className="text-sm text-slate-500">生成对比表格和综合摘要报告</p>
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="text-xs px-2 py-0.5 bg-emerald-50 text-emerald-600 rounded-full">MA-RAG QA</span>
            <span className="text-xs px-2 py-0.5 bg-emerald-50 text-emerald-600 rounded-full">趋势分析</span>
          </div>
        </div>
      </div>

      {/* 参考论文 */}
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h3 className="text-base font-semibold text-slate-800 mb-4">📚 参考论文（EMNLP 2025）</h3>
        <div className="space-y-3">
          <div className="flex items-start gap-3 p-3 rounded-lg bg-slate-50">
            <span className="px-2 py-0.5 bg-blue-100 text-blue-700 text-xs rounded font-medium">MA-RAG</span>
            <div>
              <p className="text-sm text-slate-700">Multi-Agent Retrieval-Augmented Generation for Academic Literature Understanding</p>
              <p className="text-xs text-slate-400 mt-0.5">Planner → Step Definer → Extractor → QA 链式推理</p>
            </div>
          </div>
          <div className="flex items-start gap-3 p-3 rounded-lg bg-slate-50">
            <span className="px-2 py-0.5 bg-violet-100 text-violet-700 text-xs rounded font-medium">DocAgent</span>
            <div>
              <p className="text-sm text-slate-700">Interactive Document Reading with Structured Outline Extraction</p>
              <p className="text-xs text-slate-400 mt-0.5">结构化大纲提取 + 互动式阅读 + Reviewer 交叉验证</p>
            </div>
          </div>
          <div className="flex items-start gap-3 p-3 rounded-lg bg-slate-50">
            <span className="px-2 py-0.5 bg-amber-100 text-amber-700 text-xs rounded font-medium">GraphAgent</span>
            <div>
              <p className="text-sm text-slate-700">Graph-based Multi-Agent Task Planning for Complex Reasoning</p>
              <p className="text-xs text-slate-400 mt-0.5">图生成 → 任务规划 → 执行 三智能体解耦</p>
            </div>
          </div>
        </div>
      </div>

      {/* LLM 模式 */}
      <div className="mt-6 bg-white rounded-xl border border-slate-200 p-6">
        <h3 className="text-base font-semibold text-slate-800 mb-3">🔌 接入模式</h3>
        <div className="flex flex-wrap gap-3">
          <div className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-50 border border-blue-100">
            <span className="text-lg">☁️</span>
            <span className="text-sm text-slate-700">DeepSeek API</span>
            <span className="text-xs text-blue-500">（默认）</span>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-lg">💻</span>
            <span className="text-sm text-slate-700">Ollama 本地</span>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-50 border border-emerald-100">
            <span className="text-lg">🔄</span>
            <span className="text-sm text-slate-700">模拟模式</span>
            <span className="text-xs text-emerald-500">（无 API 时自动降级）</span>
          </div>
        </div>
      </div>
    </div>
  )
}
