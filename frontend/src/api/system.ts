import { apiClient } from './client'

export interface ApiSpecification {
  openapi: string

  info: {
    title: string
    version: string
    description?: string
  }

  paths: Record<string, unknown>
}

export async function getApiSpecification(
  signal?: AbortSignal
): Promise<ApiSpecification> {
  const response =
    await apiClient.get<ApiSpecification>(
      '/openapi.json',
      { signal }
    )

  return response.data
}
