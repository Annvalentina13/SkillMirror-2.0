import { apiClient } from '../../api/client'

import type {
  LoginRequest,
  RegisterRequest,
  TokenResponse,
  UserResponse,
  ProfileResponse,
  ProfileUpdate,
} from './types'

const AUTH_BASE = '/api/v1/auth'

export const authApi = {
  async register(
    payload: RegisterRequest
  ): Promise<UserResponse> {
    const response = await apiClient.post<UserResponse>(
      `${AUTH_BASE}/register`,
      payload
    )

    return response.data
  },

  async login(
    payload: LoginRequest
  ): Promise<TokenResponse> {
    const response = await apiClient.post<TokenResponse>(
      `${AUTH_BASE}/login`,
      payload
    )

    return response.data
  },

  async getMe(): Promise<UserResponse> {
    const response = await apiClient.get<UserResponse>(
      `${AUTH_BASE}/me`
    )

    return response.data
  },

  async getProfile(): Promise<ProfileResponse> {
    const response = await apiClient.get<ProfileResponse>(
      `${AUTH_BASE}/profile`
    )

    return response.data
  },

  async updateProfile(
    payload: ProfileUpdate
  ): Promise<ProfileResponse> {
    const response = await apiClient.put<ProfileResponse>(
      `${AUTH_BASE}/profile`,
      payload
    )

    return response.data
  },
}
