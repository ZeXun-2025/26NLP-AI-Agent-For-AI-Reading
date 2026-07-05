import type { ComprehensiveSummary } from '../services/api'

interface SummaryTableProps {
  summary: ComprehensiveSummary
}

function MarkdownRenderer({ content }: { content: string }) {
  // 简单的 Markdown 渲染（将 **text** 转换为加粗，处理换行）
  const rendered = content
    .split('\n')
    .map((line, i) => {
      // 标题行
      if (line.startsWith('### ')) {
        return <h3 key={i} className="text-lg font-semibold text-slate-800 mt-4 mb-2">{line.slice(4)}</h3>
      }
      if (line.startsWith('## ')) {
        return <h2 key={i} className="text-xl font-bold text-slate-800 mt-5 mb-3">{line.slice(3)}</h2>
      }
      if (line.startsWith('# ')) {
        return <h1 key={i} className="text-2xl font-bold text-slate-800 mt-6 mb-4">{line.slice(2)}</h1>
      }
      // 列表项
      if (line.startsWith('- ')) {
        return <li key={i} className="text-sm text-slate-600 ml-4 list-disc">{renderInline(line.slice(2))}</li>
      }
      if (line.match(/^\d+\. /)) {
        const content = line.replace(/^\d+\.\s*/, '')
        return <li key={i} className="text-sm text-slate-600 ml-4 list-decimal">{renderInline(content)}</li>
      }
      // 空行
      if (line.trim() === '') {
        return <div key={i} className="h-2" />
      }
      // 表格行
      if (line.startsWith('|')) {
        return <p key={i} className="text-sm text-slate-600 font-mono">{line}</p>
      }
      // 普通段落
      return <p key={i} className="text-sm text-slate-600 mb-1">{renderInline(line)}</p>
    })

  return <div>{rendered}</div>
}

function renderInline(text: string): React.ReactNode {
  // 加粗: **text**
  const parts = text.split(/(\*\*[^*]+\*\*)/g)
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i} className="font-semibold text-slate-700">{part.slice(2, -2)}</strong>
    }
    return part
  })
}

export default function SummaryTable({ summary }: SummaryTableProps) {
  return (
    <div className="space-y-6">
      {/* 综合概述 */}
      <section className="bg-white rounded-xl border border-slate-200 p-5">
        <h2 className="text-lg font-semibold text-slate-800 mb-3 flex items-center gap-2">
          <span>📝</span> 综合摘要报告
        </h2>
        <div className="prose prose-sm max-w-none text-slate-600 leading-relaxed">
          <MarkdownRenderer content={summary.overview} />
        </div>
      </section>

      {/* 对比表格 */}
      {summary.comparison_table.length > 0 && (
        <section className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <div className="p-5 pb-0">
            <h2 className="text-lg font-semibold text-slate-800 flex items-center gap-2">
              <span>📊</span> 论文对比分析
            </h2>
          </div>
          <div className="overflow-x-auto p-5 pt-3">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b-2 border-slate-200">
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">论文</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">任务</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">方法类别</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">数据集</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">指标</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">关键结果</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">优势</th>
                  <th className="text-left py-3 px-3 text-slate-600 font-semibold whitespace-nowrap">局限</th>
                </tr>
              </thead>
              <tbody>
                {summary.comparison_table.map((row, idx) => (
                  <tr key={row.paper_id} className={idx % 2 === 0 ? 'bg-slate-50' : 'bg-white'}>
                    <td className="py-3 px-3 text-slate-700 font-medium max-w-[200px]">{row.title}</td>
                    <td className="py-3 px-3 text-slate-600">{row.task}</td>
                    <td className="py-3 px-3">
                      <span className="px-2 py-0.5 bg-blue-50 text-blue-600 text-xs rounded-full">
                        {row.method_category}
                      </span>
                    </td>
                    <td className="py-3 px-3 text-slate-600">{row.dataset}</td>
                    <td className="py-3 px-3 text-slate-600">{row.metric}</td>
                    <td className="py-3 px-3 text-slate-600">{row.key_result}</td>
                    <td className="py-3 px-3 text-emerald-600 text-xs">{row.strength}</td>
                    <td className="py-3 px-3 text-amber-600 text-xs">{row.weakness}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* 研究趋势 */}
      {summary.key_trends.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <section className="bg-white rounded-xl border border-slate-200 p-5">
            <h3 className="text-base font-semibold text-slate-800 mb-3 flex items-center gap-2">
              <span>📈</span> 关键研究趋势
            </h3>
            <ul className="space-y-2">
              {summary.key_trends.map((trend, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-slate-600">
                  <span className="text-blue-500 mt-0.5">▸</span>
                  {trend}
                </li>
              ))}
            </ul>
          </section>

          <section className="bg-white rounded-xl border border-slate-200 p-5">
            <h3 className="text-base font-semibold text-slate-800 mb-3 flex items-center gap-2">
              <span>🔮</span> 未来研究方向
            </h3>
            <ul className="space-y-2">
              {summary.future_directions.map((dir, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-slate-600">
                  <span className="text-violet-500 mt-0.5">▸</span>
                  {dir}
                </li>
              ))}
            </ul>
          </section>
        </div>
      )}
    </div>
  )
}
