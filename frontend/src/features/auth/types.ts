export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
  full_name: string
}

export interface TokenResponse {
  access_token: string
  token_type?: string
}

export interface UserResponse {
  id: string
  email: string
  is_active: boolean
  created_at: string
}

export interface ProfileResponse {
  user_id: string
  full_name: string
  education: string | null
  experience_years: number
  interests: string | null
  country: string | null
}

export interface ProfileUpdate {
  full_name: string
  education?: string | null
  experience_years?: number
  interests?: string | null
  country?: string | null
}
