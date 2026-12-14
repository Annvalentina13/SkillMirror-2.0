import axios from 'axios'
import { env } from '../config/env'

export const apiClient = axios.create({
  baseURL: env.API_BASE_URL,
  timeout: env.API_TIMEOUT_MS,

  headers: {
    Accept: 'application/json',
  },
})

let accessToken: string | null = null

export function setApiAccessToken(
  token: string | null
): void {
  accessToken = token
}

apiClient.interceptors.request.use(
  (config) => {
    if (accessToken) {
      config.headers.Authorization =
        `Bearer ${accessToken}`
    }

    return config
  }
)
