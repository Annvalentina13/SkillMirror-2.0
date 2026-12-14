import { apiClient } from '../../api/client'
import type { GapResult } from '../skills/api'

export interface ResumeResult {
  skills: string[]
  sections: Record<string, boolean>
  word_count: number
  completeness_percent: number
  recommendations: string[]
  skill_gap?: GapResult | null
  warnings?: string[]
}

export const resumeApi = {
  async evaluate(text: string) {
    return (
      await apiClient.post<ResumeResult>(
        '/api/v1/resumes/evaluate',
        { text }
      )
    ).data
  },

  async upload(file: File, targetSkills: string) {
    const form = new FormData()

    form.append('file', file)
    form.append('target_skills', targetSkills)

    return (
      await apiClient.post<ResumeResult>(
        '/api/v1/resumes/upload',
        form
      )
    ).data
  },
}
