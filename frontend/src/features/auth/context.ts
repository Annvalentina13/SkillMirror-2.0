import { createContext } from 'react'

import type {
  UserResponse,
  LoginRequest,
  RegisterRequest,
} from './types'

export interface AuthContextValue {
  user: UserResponse | null

  isAuthenticated: boolean
  isLoading: boolean

  login: (payload: LoginRequest) => Promise<void>

  register: (
    payload: RegisterRequest
  ) => Promise<void>

  logout: () => void
}

export const AuthContext =
  createContext<AuthContextValue | undefined>(
    undefined
  )
