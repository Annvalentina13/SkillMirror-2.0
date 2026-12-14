import { apiClient } from '../../api/client'

export interface ExtractionResult {
  skills: string[]
  evidence: {
    skill: string
    matched_alias: string
    start: number
    end: number
  }[]
  taxonomy_size: number
}

export interface GapResult {
  matched: string[]
  missing: string[]
  additional: string[]
  readiness_percent: number
  matched_count: number
  required_count: number
}

export const skillsApi = {
  async extract(text: string) {
    return (
      await apiClient.post<ExtractionResult>(
        '/api/v1/skills/extract',
        { text }
      )
    ).data
  },

  async gap(skills: string[], requiredSkills: string[]) {
    return (
      await apiClient.post<GapResult>(
        '/api/v1/skills/gap',
        {
          skills,
          required_skills: requiredSkills,
        }
      )
    ).data
  },
}

export function parseSkills(text: string): string[] {
  return [
    ...new Set(
      text
        .split(/[,\n;]+/)
        .map((skill) => skill.trim())
        .filter(Boolean)
    ),
  ]
}
