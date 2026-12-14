import { apiClient } from '../../api/client'

export type Country =
  'in' | 'gb' | 'us' | 'ca' | 'au' |
  'de' | 'fr' | 'sg' | 'nl' | 'nz'

export type EmploymentType =
  'all' | 'full_time' | 'part_time' |
  'contract' | 'internship'

export interface OpportunitySearch {
  query: string
  location: string
  country: Country
  employment_type: EmploymentType
  page: number
  page_size: number
  skills: string[]
}

export interface Opportunity {
  id: string
  provider: string
  title: string
  company: string
  location: string
  country: string
  description?: string
  category?: string | null
  employment_type?: string | null
  salary_min?: number | null
  salary_max?: number | null
  salary_currency?: string | null
  salary_is_predicted?: boolean | null
  posted_at?: string | null
  apply_url: string
  required_skills?: string[]
  matched_skills?: string[]
  missing_skills?: string[]
  compatibility_score?: number | null
}

export interface OpportunitySearchResult {
  provider: string
  query: string
  country: string
  page: number
  page_size: number
  total_results: number
  opportunities: Opportunity[]
  warnings?: string[]
}

export interface DistributionItem {
  name: string
  count: number
}

export interface MarketResult {
  provider: string
  query: string
  country: string
  is_demo: boolean
  analyzed_opportunities: number
  total_search_results: number

  top_skills: {
    skill: string
    mentions: number
    demand_percent: number
  }[]

  locations: DistributionItem[]
  employment_types: DistributionItem[]

  salary_summaries: {
    currency: string
    observations: number
    average_midpoint: number
    median_midpoint: number
    minimum_reported: number
    maximum_reported: number
    predicted_observations: number
  }[]

  warnings?: string[]
}

export const applicationStatuses = [
  'saved',
  'applied',
  'assessment',
  'interview',
  'offer',
  'rejected',
  'withdrawn',
] as const

export type ApplicationStatus =
  typeof applicationStatuses[number]

export interface ApplicationInput {
  company: string
  job_title: string
  location?: string | null
  job_url?: string | null
  opportunity_id?: string | null
  status?: ApplicationStatus
  applied_on?: string | null
  deadline?: string | null
  notes?: string | null
}

export interface ApplicationRecord extends ApplicationInput {
  id: string
  created_at: string
  updated_at: string
}

export interface ApplicationStatistics {
  total: number
  by_status: Record<string, number>
  upcoming_deadlines: number
  overdue_deadlines: number
}

export const employmentApi = {
  async providers() {
    return (await apiClient.get<unknown>(
      '/api/v1/opportunities/providers'
    )).data
  },

  async search(payload: OpportunitySearch) {
    return (await apiClient.post<OpportunitySearchResult>(
      '/api/v1/opportunities/search',
      payload
    )).data
  },

  async bookmarks() {
    return (await apiClient.get<unknown>(
      '/api/v1/opportunities/bookmarks'
    )).data
  },

  async saveBookmark(opportunity: Opportunity) {
    return (await apiClient.post<unknown>(
      '/api/v1/opportunities/bookmarks',
      opportunity
    )).data
  },

  async deleteBookmark(id: string) {
    await apiClient.delete(
      `/api/v1/opportunities/bookmarks/${encodeURIComponent(id)}`
    )
  },

  async market(payload: OpportunitySearch) {
    return (await apiClient.post<MarketResult>(
      '/api/v1/market/analyze',
      payload
    )).data
  },

  async applications(status?: ApplicationStatus) {
    return (await apiClient.get<ApplicationRecord[]>(
      '/api/v1/applications',
      { params: { status, limit: 100, offset: 0 } }
    )).data
  },

  async statistics() {
    return (await apiClient.get<ApplicationStatistics>(
      '/api/v1/applications/statistics'
    )).data
  },

  async createApplication(payload: ApplicationInput) {
    return (await apiClient.post<ApplicationRecord>(
      '/api/v1/applications',
      payload
    )).data
  },

  async updateApplication(
    id: string,
    payload: Partial<Omit<ApplicationInput, 'opportunity_id'>>
  ) {
    return (await apiClient.patch<ApplicationRecord>(
      `/api/v1/applications/${encodeURIComponent(id)}`,
      payload
    )).data
  },

  async deleteApplication(id: string) {
    await apiClient.delete(
      `/api/v1/applications/${encodeURIComponent(id)}`
    )
  },
}
