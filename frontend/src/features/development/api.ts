import { apiClient } from '../../api/client'

export interface CurriculumItem {
  skill: string
  estimated_hours: number
  prerequisites: string[]
  topics: string[]
  practical_project: string
  recommended_resource: string
  is_curated: boolean
}

export interface RoadmapItem extends CurriculumItem {
  order: number
  start_week: number
  end_week: number
  is_prerequisite: boolean
}

export interface RoadmapResponse {
  career: string
  matched_skills: string[]
  missing_skills: string[]
  readiness_percent: number
  weekly_hours: number
  estimated_total_hours: number
  estimated_total_weeks: number
  roadmap: RoadmapItem[]
  warnings?: string[]
}

export type Difficulty =
  'all' | 'beginner' | 'intermediate' | 'advanced'

export interface QuestionRequest {
  skills: string[]
  difficulty: Difficulty
  count: number
}

export interface InterviewQuestion {
  id: string
  skill: string
  difficulty: string
  prompt: string
}

export interface AssessmentQuestion extends InterviewQuestion {
  options: string[]
}

export interface QuestionFeedback {
  question_id: string
  skill: string
  correct: boolean
  selected_index: number
  correct_index: number
  explanation: string
}

export interface AssessmentResult {
  total_questions: number
  correct_answers: number
  incorrect_answers: number
  score_percent: number
  feedback: QuestionFeedback[]
  recommended_skills: string[]
  warnings: string[]
}

export interface InterviewFeedback {
  question_id: string
  skill: string
  concept_coverage_percent: number
  matched_concepts: string[]
  missing_concepts: string[]
  reference_answer: string
  recommendations: string[]
  warnings: string[]
}

export const developmentApi = {
  async curriculum() {
    return (await apiClient.get<CurriculumItem[]>(
      '/api/v1/learning/curriculum'
    )).data
  },

  async curriculumDetail(skill: string) {
    return (await apiClient.get<CurriculumItem>(
      `/api/v1/learning/curriculum/${encodeURIComponent(skill)}`
    )).data
  },

  async careerRoadmap(
    slug: string,
    existingSkills: string[],
    weeklyHours: number
  ) {
    return (await apiClient.post<RoadmapResponse>(
      `/api/v1/learning/roadmap/career/${encodeURIComponent(slug)}`,
      {
        existing_skills: existingSkills,
        weekly_hours: weeklyHours,
      }
    )).data
  },

  async customRoadmap(
    career: string,
    existingSkills: string[],
    requiredSkills: string[],
    weeklyHours: number
  ) {
    return (await apiClient.post<RoadmapResponse>(
      '/api/v1/learning/roadmap',
      {
        career,
        existing_skills: existingSkills,
        required_skills: requiredSkills,
        weekly_hours: weeklyHours,
      }
    )).data
  },

  async generateAssessment(payload: QuestionRequest) {
    return (await apiClient.post<AssessmentQuestion[]>(
      '/api/v1/assessments/generate',
      payload
    )).data
  },

  async evaluateAssessment(answers: Record<string, number>) {
    return (await apiClient.post<AssessmentResult>(
      '/api/v1/assessments/evaluate',
      { answers }
    )).data
  },

  async generateInterview(payload: QuestionRequest) {
    return (await apiClient.post<InterviewQuestion[]>(
      '/api/v1/interviews/generate',
      payload
    )).data
  },

  async evaluateInterview(questionId: string, answer: string) {
    return (await apiClient.post<InterviewFeedback>(
      '/api/v1/interviews/evaluate',
      {
        question_id: questionId,
        answer,
      }
    )).data
  },
}
