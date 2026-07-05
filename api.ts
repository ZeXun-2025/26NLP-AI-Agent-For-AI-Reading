/**
 * API 服务层
 * 封装与后端的所有通信
 */

const API_BASE = '/api'

export interface AgentProgress {
  agent_type: string
  status: 'idle' | 'running' | 'completed' | 'error'
  progress: number
  message: string
  started_at: string | null
  completed_at: string | null
}

export interface TaskStatus {
  task_id: string
  status: 'pending' | 'processing' | 'completed' | 'error'
  agents: Record<string, AgentProgress>
  created_at: string
  updated_at: string
  query: string
}

export interface PaperAuthor {
  name: string
  affiliation?: string
}

export interface PaperDetail {
  paper_id: string
  title: string
  authors: PaperAuthor[]
  abstract: string
  venue: string
  year: number
  keywords: string[]
  pdf_url?: string
  arxiv_id?: string
  citation_count: number
  motivation: string
  method: string
  experiments: string
  conclusion: string
  innovation_points: string[]
}

export interface PaperSummary {
  paper_id: string
  title: string
  task: string
  method_category: string
  dataset: string
  metric: string
  key_result: string
  strength: string
  weakness: string
}

export interface ComprehensiveSummary {
  overview: string
  comparison_table: PaperSummary[]
  key_trends: string[]
  future_directions: string[]
}

export interface QueryResponse {
  task_id: string
  message: string
  status: string
}

export interface ResultResponse {
  task_id: string
  status: string
  query: string
  papers: PaperDetail[]
  summary: ComprehensiveSummary | null
}

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${url}`, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  })
  if (!response.ok) {
    const err = await response.text()
    throw new Error(`请求失败 (${response.status}): ${err}`)
  }
  return response.json()
}

/** 提交查询 */
export async function submitQuery(
  query: string,
  yearFrom?: number,
  yearTo?: number,
  venue?: string,
  maxResults?: number
): Promise<QueryResponse> {
  return request<QueryResponse>('/query', {
    method: 'POST',
    body: JSON.stringify({
      query,
      year_from: yearFrom,
      year_to: yearTo,
      venue: venue || undefined,
      max_results: maxResults || 5,
    }),
  })
}

/** 获取任务状态 */
export async function getTaskStatus(taskId: string): Promise<TaskStatus> {
  return request<TaskStatus>(`/status/${taskId}`)
}

/** 获取完整结果 */
export async function getTaskResult(taskId: string): Promise<ResultResponse> {
  return request<ResultResponse>(`/result/${taskId}`)
}

/** 获取单篇论文详情 */
export async function getPaperDetail(paperId: string): Promise<{ paper: PaperDetail }> {
  return request<{ paper: PaperDetail }>(`/paper/${paperId}`)
}

export interface QuestionResponse {
  paper_id: string
  question: string
  answer: string
}

/** 对论文进行互动问答 */
export async function askPaperQuestion(paperId: string, question: string): Promise<QuestionResponse> {
  return request<QuestionResponse>(`/paper/${paperId}/ask`, {
    method: 'POST',
    body: JSON.stringify({ question }),
  })
}

/** 获取所有论文 */
export async function listPapers(): Promise<{ papers: PaperDetail[]; total: number }> {
  return request<{ papers: PaperDetail[]; total: number }>('/papers')
}

/** 健康检查 */
export async function healthCheck(): Promise<{ status: string; version: string; llm_mode: string }> {
  return request('/health')
}
