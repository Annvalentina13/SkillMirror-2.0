import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import { toast } from 'sonner'
import { authApi } from './api'
import { useAuth } from './useAuth'
import { normalizeApiError } from '../../api/errors'

export function useProfile() {
  const { user, isAuthenticated } = useAuth()
  const queryClient = useQueryClient()

  const queryKey = ['auth', 'profile', user?.id]

  const profile = useQuery({
    queryKey,
    queryFn: () => authApi.getProfile(),
    enabled: isAuthenticated && !!user?.id,
    staleTime: 60000,
  })

  const updateProfile = useMutation({
    mutationFn: authApi.updateProfile,

    onSuccess: (data) => {
      queryClient.setQueryData(queryKey, data)

      toast.success('Profile updated successfully.')
    },

    onError: (error) => {
      toast.error(normalizeApiError(error).message)
    },
  })

  return {
    profile,
    updateProfile,
  }
}
