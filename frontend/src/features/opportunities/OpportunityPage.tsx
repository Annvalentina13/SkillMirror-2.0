import { useState } from 'react'
import {
  useMutation,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query'

import { Briefcase, Bookmark, ListChecks } from 'lucide-react'
import { toast } from 'sonner'

import { employmentApi } from '../employment/api'
import type {
  Opportunity,
  OpportunitySearch,
} from '../employment/api'

import { SearchForm } from '../employment/SearchForm'
import { normalizeApiError } from '../../api/errors'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  SkillTags,
  TextList,
  Score,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

function safeUrl(value: string): string | undefined {
  try {
    const url = new URL(value)
    return ['http:', 'https:'].includes(url.protocol)
      ? url.href
      : undefined
  } catch {
    return undefined
  }
}

export function OpportunityPage() {
  const [lastSearch, setLastSearch] =
    useState<OpportunitySearch | null>(null)

  const [showSaved, setShowSaved] = useState(false)
  const queryClient = useQueryClient()

  const search = useMutation({
    mutationFn: employmentApi.search,
  })

  const saved = useQuery({
    queryKey: ['opportunities', 'bookmarks'],
    queryFn: employmentApi.bookmarks,
    enabled: showSaved,
  })

  const save = useMutation({
    mutationFn: employmentApi.saveBookmark,

    onSuccess: async () => {
      await queryClient.invalidateQueries({
        queryKey: ['opportunities', 'bookmarks'],
      })
      toast.success('Opportunity saved.')
    },

    onError: (error) =>
      toast.error(normalizeApiError(error).message),
  })

  const remove = useMutation({
    mutationFn: employmentApi.deleteBookmark,

    onSuccess: async () => {
      await queryClient.invalidateQueries({
        queryKey: ['opportunities', 'bookmarks'],
      })
      toast.success('Bookmark removed.')
    },

    onError: (error) =>
      toast.error(normalizeApiError(error).message),
  })

  const track = useMutation({
    mutationFn: (job: Opportunity) =>
      employmentApi.createApplication({
        company: job.company,
        job_title: job.title,
        location: job.location,
        opportunity_id: job.id,
        status: 'saved',
        job_url: safeUrl(job.apply_url) ?? null,
      }),

    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({
          queryKey: ['applications'],
        }),
        queryClient.invalidateQueries({
          queryKey: ['dashboard', 'applications'],
        }),
      ])
      toast.success('Added to Application Tracker.')
    },

    onError: (error) =>
      toast.error(normalizeApiError(error).message),
  })

  function runSearch(payload: OpportunitySearch) {
    setLastSearch(payload)
    search.mutate(payload)
  }

  const result = search.data

  const savedData = saved.data

  const savedRows: unknown[] =
    Array.isArray(savedData)
      ? savedData
      : savedData &&
        typeof savedData === 'object' &&
        'items' in savedData &&
        Array.isArray(savedData.items)
        ? savedData.items
        : []

  return (
    <div className="space-y-6">
      <PageHeader
        title="Opportunity Hub"
        description="Search employment opportunities and compare their skill requirements with your existing skills."
      />

      <div className="flex flex-wrap gap-3">
        <button
          onClick={() => setShowSaved(false)}
          className={!showSaved ? buttonClass : secondaryButtonClass}
        >
          Search opportunities
        </button>

        <button
          onClick={() => setShowSaved(true)}
          className={showSaved ? buttonClass : secondaryButtonClass}
        >
          <Bookmark size={16} />
          Saved opportunities
        </button>
      </div>

      {showSaved ? (
        <Panel title="Saved opportunities">
          {saved.isPending && <LoadingState />}
          {saved.isError && <ErrorState error={saved.error} />}

          {saved.isSuccess && (
            <div className="space-y-4">
              {savedRows.map((item, index) => {
                if (!item || typeof item !== 'object') return null

                const row = item as Record<string, unknown>

                const nested =
                  row.opportunity &&
                  typeof row.opportunity === 'object'
                    ? row.opportunity as Record<string, unknown>
                    : row

                const bookmarkId =
                  typeof row.bookmark_id === 'string'
                    ? row.bookmark_id
                    : typeof row.id === 'string' &&
                      row.id !== nested.id
                      ? row.id
                      : undefined

                return (
                  <div key={index} className="rounded-xl border border-slate-700 p-5">
                    <h3 className="font-semibold">
                      {String(nested.title ?? nested.job_title ?? 'Saved opportunity')}
                    </h3>

                    <p className="mt-2 text-sm text-slate-400">
                      {String(nested.company ?? '')}
                    </p>

                    <p className="mt-2 text-sm text-slate-400">
                      {String(nested.location ?? '')}
                    </p>

                    {bookmarkId && (
                      <button
                        disabled={remove.isPending}
                        onClick={() => remove.mutate(bookmarkId)}
                        className={`mt-4 ${secondaryButtonClass}`}
                      >
                        Remove bookmark
                      </button>
                    )}
                  </div>
                )
              })}

              {!savedRows.length && (
                <EmptyState message="No supported saved opportunity entries were returned." />
              )}

              <details>
                <summary className="cursor-pointer text-xs text-slate-500">
                  Bookmark response details
                </summary>
                <pre className="mt-3 overflow-auto whitespace-pre-wrap text-xs text-slate-400">
                  {JSON.stringify(savedData, null, 2)}
                </pre>
              </details>
            </div>
          )}
        </Panel>
      ) : (
        <>
          <Panel title="Find opportunities">
            <SearchForm
              pending={search.isPending}
              onSubmit={runSearch}
            />
          </Panel>

          {search.isPending && <LoadingState />}
          {search.isError && <ErrorState error={search.error} />}

          {result && (
            <>
              <Panel>
                <p className="font-semibold">
                  {result.total_results} search results
                </p>
                <p className="mt-2 text-sm text-slate-400">
                  Source: {result.provider}
                </p>

                <p className="mt-3 text-xs text-amber-300">
                  Results may include demonstration data. Verify the provider and employer listing before applying.
                </p>

                {!!result.warnings?.length && (
                  <div className="mt-4">
                    <TextList items={result.warnings} />
                  </div>
                )}
              </Panel>

              {!result.opportunities.length && (
                <EmptyState message="No opportunities match your search." />
              )}

              <div className="grid gap-5 xl:grid-cols-2">
                {result.opportunities.map((job) => {
                  const url = safeUrl(job.apply_url)

                  return (
                    <Panel key={job.id}>
                      <div className="space-y-4">
                        <Briefcase className="text-blue-400" />

                        <h3 className="text-xl font-semibold">
                          {job.title}
                        </h3>

                        <p className="text-sm text-slate-300">
                          {job.company} | {job.location}
                        </p>

                        <p className="text-xs text-slate-500">
                          {job.employment_type ?? 'Employment type not specified'}
                          {' | '}{job.provider}
                        </p>

                        <details>
                          <summary className="cursor-pointer text-sm text-blue-400">
                            Job description
                          </summary>
                          <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-slate-400">
                            {job.description || 'No description available.'}
                          </p>
                        </details>

                        {(job.salary_min != null || job.salary_max != null) && (
                          <p className="text-sm text-slate-300">
                            Salary: {job.salary_currency ?? ''}
                            {' '}{job.salary_min?.toLocaleString() ?? '?'}
                            {' - '}{job.salary_max?.toLocaleString() ?? '?'}
                            {job.salary_is_predicted ? ' (estimated)' : ''}
                          </p>
                        )}

                        {job.compatibility_score != null && (
                          <Score
                            label="Skill compatibility"
                            value={job.compatibility_score}
                          />
                        )}

                        <div>
                          <p className="mb-2 text-sm">Required skills</p>
                          <SkillTags skills={job.required_skills ?? []} />
                        </div>

                        <div>
                          <p className="mb-2 text-sm">Matched skills</p>
                          <SkillTags
                            skills={job.matched_skills ?? []}
                            tone="green"
                          />
                        </div>

                        <div>
                          <p className="mb-2 text-sm">Missing skills</p>
                          <SkillTags
                            skills={job.missing_skills ?? []}
                            tone="red"
                          />
                        </div>

                        <div className="flex flex-wrap gap-2 border-t border-slate-800 pt-4">
                          <button
                            disabled={save.isPending}
                            onClick={() => save.mutate(job)}
                            className={secondaryButtonClass}
                          >
                            <Bookmark size={16} />
                            Save
                          </button>

                          <button
                            disabled={track.isPending}
                            onClick={() => track.mutate(job)}
                            className={secondaryButtonClass}
                          >
                            <ListChecks size={16} />
                            Track
                          </button>

                          {url && (
                            <a
                              href={url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className={buttonClass}
                            >
                              View listing
                            </a>
                          )}
                        </div>
                      </div>
                    </Panel>
                  )
                })}
              </div>

              {lastSearch && (
                <div className="flex items-center justify-between gap-3">
                  <button
                    disabled={search.isPending || result.page <= 1}
                    onClick={() => runSearch({
                      ...lastSearch,
                      page: result.page - 1,
                    })}
                    className={secondaryButtonClass}
                  >
                    Previous
                  </button>

                  <span className="text-sm">Page {result.page}</span>

                  <button
                    disabled={
                      search.isPending ||
                      result.page >= 100 ||
                      result.page * result.page_size >= result.total_results
                    }
                    onClick={() => runSearch({
                      ...lastSearch,
                      page: result.page + 1,
                    })}
                    className={secondaryButtonClass}
                  >
                    Next
                  </button>
                </div>
              )}
            </>
          )}
        </>
      )}

      <p className="text-xs text-slate-500">
        Skill compatibility measures skill overlap, not eligibility or hiring probability.
      </p>
    </div>
  )
}
