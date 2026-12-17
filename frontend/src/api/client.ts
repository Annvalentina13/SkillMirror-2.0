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

let unauthorizedHandler: (() => void) | null = null

export function setApiAccessToken(
  token: string | null
): void {
  accessToken = token
}

export function setUnauthorizedHandler(
  handler: (() => void) | null
): void {
  unauthorizedHandler = handler
}

apiClient.interceptors.request.use(
  (config) => {
    // AI generation can involve several sequential provider requests.
    // Keep the normal timeout for unrelated API requests.
    if (/(?:^|\/)(?:assessments|interviews)\/generate\/?(?:\?.*)?$/.test(config.url ?? '')) {
      config.timeout = Math.max(config.timeout ?? 0, 360_000)
    } else if (/(?:^|\/)interviews\/evaluate\/?(?:\?.*)?$/.test(config.url ?? '')) {
      config.timeout = Math.max(config.timeout ?? 0, 130_000)
    }

    if (accessToken) {
      config.headers.Authorization =
        `Bearer ${accessToken}`
    }

    return config
  }
)

apiClient.interceptors.response.use(
  (response) => response,

  (error: unknown) => {
    if (
      axios.isAxiosError(error) &&
      error.response?.status === 401 &&
      accessToken !== null
    ) {
      const sentToken =
        error.config?.headers?.get('Authorization')

      if (sentToken === `Bearer ${accessToken}`) {
        accessToken = null
        unauthorizedHandler?.()
      }
    }

    return Promise.reject(error)
  }
)
