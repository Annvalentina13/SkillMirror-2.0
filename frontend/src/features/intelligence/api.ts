import { apiClient } from '../../api/client'

export type CopilotMode =
  'general' | 'career' | 'skills' | 'resume' |
  'interview' | 'portfolio' | 'learning'

export interface CopilotStatus {
  active_provider: string
  external_ai_configured: boolean
  model?: string | null
  local_guidance_available?: boolean
}

export interface CopilotRequest {
  question: string
  target_career?: string
  existing_skills: string[]
  required_skills: string[]
  mode: CopilotMode
  allow_external_ai: boolean
}

export interface CopilotResponse {
  provider: string
  model?: string | null
  answer: string
  ai_generated: boolean
  finish_reason?: string | null
  truncated?: boolean
  matched_skills?: string[]
  missing_skills?: string[]
  readiness_percent?: number | null
  recommendations?: string[]
  warnings?: string[]
}

export interface PortfolioRepository {
  name: string
  url: string
  description?: string | null
  language?: string | null
  stars?: number
  forks?: number
  is_fork?: boolean
  archived?: boolean
  has_license?: boolean
  topics?: string[]
  updated_at?: string | null
}

export interface PortfolioResult {
  username: string
  analyzed_repositories: number
  original_repositories: number
  forked_repositories: number
  archived_repositories: number
  total_stars: number
  description_coverage_percent: number
  license_coverage_percent: number
  topic_coverage_percent: number

  languages: {
    language: string
    repositories: number
    percentage: number
  }[]

  repositories: PortfolioRepository[]
  recommendations: string[]
  warnings: string[]
}

export const intelligenceApi = {
  async copilotStatus() {
    return (await apiClient.get<CopilotStatus>(
      '/api/v1/copilot/status'
    )).data
  },

  async chat(payload: CopilotRequest) {
    return (await apiClient.post<CopilotResponse>(
      '/api/v1/copilot/chat',
      payload
    )).data
  },

  async skillAdvice(payload: CopilotRequest) {
    return (await apiClient.post<CopilotResponse>(
      '/api/v1/copilot/skill-advice',
      payload
    )).data
  },

  async interviewFeedback(payload: CopilotRequest) {
    return (await apiClient.post<CopilotResponse>(
      '/api/v1/copilot/interview-feedback',
      payload
    )).data
  },

  async analyzePortfolio(
    username: string,
    maxRepositories: number
  ) {
    return (await apiClient.post<PortfolioResult>(
      '/api/v1/portfolio/analyze',
      {
        username,
        max_repositories: maxRepositories,
      }
    )).data
  },
}
