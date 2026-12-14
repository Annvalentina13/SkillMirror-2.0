import axios from 'axios'

export interface ApiError {
  status: number | null
  message: string
  code: string
  details?: unknown
}

export function normalizeApiError(
  error: unknown
): ApiError {
  if (axios.isAxiosError(error)) {
    const status = error.response?.status ?? null
    const data = error.response?.data

    let message = 'An unexpected API error occurred.'

    if (!error.response) {
      message =
        error.code === 'ECONNABORTED'
          ? 'The request timed out.'
          : 'Unable to connect to the backend.'
    } else if (typeof data?.detail === 'string') {
      message = data.detail
    } else if (typeof data?.message === 'string') {
      message = data.message
    } else if (status === 401) {
      message = 'Authentication is required.'
    } else if (status === 403) {
      message = 'You do not have permission.'
    } else if (status === 404) {
      message = 'The requested resource was not found.'
    } else if (status === 422) {
      message = 'Please check the submitted information.'
    } else if (status === 429) {
      message = 'Too many requests. Try again later.'
    } else if (status !== null && status >= 500) {
      message = 'The server encountered an error.'
    }

    return {
      status,
      message,
      code: error.code ?? 'API_ERROR',
      details: data?.detail,
    }
  }

  return {
    status: null,
    message:
      error instanceof Error
        ? error.message
        : 'An unexpected error occurred.',
    code: 'UNKNOWN_ERROR',
  }
}
