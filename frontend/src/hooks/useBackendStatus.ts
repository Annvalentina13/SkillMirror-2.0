import { useQuery } from '@tanstack/react-query'
import { getApiSpecification } from '../api/system'

export function useBackendStatus() {
  return useQuery({
    queryKey: ['system', 'backend-status'],

    queryFn: ({ signal }) =>
      getApiSpecification(signal),

    staleTime: 30000,
    retry: false,
    refetchOnReconnect: true,
  })
}
