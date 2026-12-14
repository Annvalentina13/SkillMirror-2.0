import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'

import { toast } from 'sonner'
import { AuthContext } from './context'
import { authApi } from './api'

import {
  setApiAccessToken,
  setUnauthorizedHandler,
} from '../../api/client'

import { queryClient } from '../../lib/queryClient'

import type {
  UserResponse,
  LoginRequest,
  RegisterRequest,
} from './types'

interface AuthProviderProps {
  children: ReactNode
}

export function AuthProvider({
  children,
}: AuthProviderProps) {
  const [user, setUser] =
    useState<UserResponse | null>(null)

  const [isLoading, setIsLoading] =
    useState(false)

  useEffect(() => {
    setUnauthorizedHandler(() => {
      setApiAccessToken(null)
      setUser(null)
      queryClient.clear()

      toast.error(
        'Your session has expired. Please sign in again.'
      )
    })

    return () => {
      setUnauthorizedHandler(null)
    }
  }, [])

  async function establishSession(
    payload: LoginRequest
  ): Promise<void> {
    const token = await authApi.login(payload)

    setApiAccessToken(token.access_token)

    const currentUser = await authApi.getMe()

    setUser(currentUser)
  }

  async function login(
    payload: LoginRequest
  ): Promise<void> {
    setIsLoading(true)
    setApiAccessToken(null)
    setUser(null)
    queryClient.clear()

    try {
      await establishSession(payload)
    } catch (error) {
      setApiAccessToken(null)
      setUser(null)
      throw error
    } finally {
      setIsLoading(false)
    }
  }

  async function register(
    payload: RegisterRequest
  ): Promise<void> {
    setIsLoading(true)
    setApiAccessToken(null)
    setUser(null)
    queryClient.clear()

    try {
      await authApi.register(payload)

      await establishSession({
        email: payload.email,
        password: payload.password,
      })
    } catch (error) {
      setApiAccessToken(null)
      setUser(null)
      throw error
    } finally {
      setIsLoading(false)
    }
  }

  function logout(): void {
    setApiAccessToken(null)
    setUser(null)
    queryClient.clear()
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: user !== null,
        isLoading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
