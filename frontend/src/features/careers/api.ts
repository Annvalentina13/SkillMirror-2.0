import { apiClient } from '../../api/client'

export interface CareerSummary {
  id: string
  slug: string
  title: string
  category: string
  description: string
}

export interface CareerDetail extends CareerSummary {
  skill_requirements: {
    skill: {
      id: string
      name: string
      category: string | null
    }
    weight: number
    is_required: boolean
  }[]
}

export interface CareerPageResponse {
  items: CareerSummary[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface CareerFilters {
  q?: string
  category?: string
  skill?: string
  page: number
  page_size: number
}

const BASE = '/api/v1/careers'

export const careerApi = {
  async search(params: CareerFilters) {
    return (
      await apiClient.get<CareerPageResponse>(
        BASE,
        { params }
      )
    ).data
  },

  async categories() {
    return (
      await apiClient.get<string[]>(`${BASE}/categories`)
    ).data
  },

  async detail(slug: string) {
    return (
      await apiClient.get<CareerDetail>(
        `${BASE}/${encodeURIComponent(slug)}`
      )
    ).data
  },

  async bookmarks() {
    return (
      await apiClient.get<CareerSummary[]>(
        `${BASE}/bookmarks`
      )
    ).data
  },

  async setBookmark(id: string, saved: boolean) {
    const url =
      `${BASE}/bookmarks/${encodeURIComponent(id)}`

    if (saved) {
      await apiClient.put(url)
    } else {
      await apiClient.delete(url)
    }
  },
}
