import type { ReactNode } from 'react'

import { QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'sonner'

import { queryClient } from '../lib/queryClient'
import { AuthProvider } from '../features/auth/AuthProvider'

interface AppProvidersProps {
  children: ReactNode
}

export function AppProviders({
  children,
}: AppProvidersProps) {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AuthProvider>
          {children}

          <Toaster
            position="top-right"
            richColors
            closeButton
          />
        </AuthProvider>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
