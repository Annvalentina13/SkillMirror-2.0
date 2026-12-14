import { QueryClient } from '@tanstack/react-query'
import { normalizeApiError } from '../api/errors'

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60 * 1000,

      gcTime: 5 * 60 * 1000,

      refetchOnWindowFocus: false,

      retry: (failureCount, error) => {
        const { status } = normalizeApiError(error)

        if (
          status !== null &&
          status >= 400 &&
          status < 500
        ) {
          return false
        }

        return failureCount < 2
      },
    },

    mutations: {
      retry: false,
    },
  },
})
