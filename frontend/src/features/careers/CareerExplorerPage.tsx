import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  Compass,
  Bookmark,
  ArrowRight,
  ArrowLeft,
  Search,
} from 'lucide-react'

import { toast } from 'sonner'
import { careerApi } from './api'
import type { CareerSummary } from './api'
import { useAuth } from '../auth/useAuth'
import { normalizeApiError } from '../../api/errors'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  inputClass,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

export function CareerExplorerPage() {
  const { user } = useAuth()
  const queryClient = useQueryClient()

  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [skill, setSkill] = useState('')
  const [page, setPage] = useState(1)
  const [savedOnly, setSavedOnly] = useState(false)
  const [selected, setSelected] = useState<string | null>(null)

  const categories = useQuery({
    queryKey: ['careers', 'categories'],
    queryFn: careerApi.categories,
  })

  const careers = useQuery({
    queryKey: ['careers', 'search', search, category, skill, page],
    queryFn: () => careerApi.search({
      q: search || undefined,
      category: category || undefined,
      skill: skill.trim() || undefined,
      page,
      page_size: 9,
    }),
    enabled: !savedOnly,
  })

  const bookmarks = useQuery({
    queryKey: ['careers', 'bookmarks', user?.id],
    queryFn: careerApi.bookmarks,
  })

  const detail = useQuery({
    queryKey: ['careers', 'detail', selected],
    queryFn: () => careerApi.detail(selected!),
    enabled: selected !== null,
  })

  const bookmarkMutation = useMutation({
    mutationFn: ({
      id,
      saved,
    }: {
      id: string
      saved: boolean
    }) => careerApi.setBookmark(id, saved),

    onSuccess: async (_, variables) => {
      await Promise.all([
        queryClient.invalidateQueries({
          queryKey: ['careers', 'bookmarks'],
        }),
        queryClient.invalidateQueries({
          queryKey: ['dashboard', 'bookmarks'],
        }),
      ])

      toast.success(
        variables.saved
          ? 'Career saved.'
          : 'Career removed from bookmarks.'
      )
    },

    onError: (error) => {
      toast.error(normalizeApiError(error).message)
    },
  })

  const savedIds = new Set(
    bookmarks.data?.map((career) => career.id) ?? []
  )

  const items: CareerSummary[] = savedOnly
    ? bookmarks.data ?? []
    : careers.data?.items ?? []

  const activeQuery = savedOnly ? bookmarks : careers

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setPage(1)
    setSearch(searchInput.trim())
  }

  function toggleBookmark(career: CareerSummary) {
    bookmarkMutation.mutate({
      id: career.id,
      saved: !savedIds.has(career.id),
    })
  }

  if (selected !== null) {
    return (
      <div className="space-y-6">
        <button
          type="button"
          onClick={() => setSelected(null)}
          className={secondaryButtonClass}
        >
          <ArrowLeft size={16} />
          Back to careers
        </button>

        {detail.isPending && <LoadingState />}
        {detail.isError && <ErrorState error={detail.error} />}

        {detail.data && (
          <>
            <Panel>
              <p className="text-sm text-blue-400">
                {detail.data.category}
              </p>
              <h2 className="mt-3 text-3xl font-bold">
                {detail.data.title}
              </h2>
              <p className="mt-5 leading-relaxed text-slate-300">
                {detail.data.description}
              </p>

              <button
                type="button"
                disabled={bookmarkMutation.isPending || !bookmarks.isSuccess}
                onClick={() => toggleBookmark(detail.data!)}
                className={`mt-6 ${buttonClass}`}
              >
                <Bookmark size={18} />
                {savedIds.has(detail.data.id)
                  ? 'Remove bookmark'
                  : 'Save career'}
              </button>
            </Panel>

            <Panel title="Career skill requirements">
              <div className="space-y-3">
                {detail.data.skill_requirements.map((item) => (
                  <div
                    key={item.skill.id}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-950 p-4"
                  >
                    <div>
                      <p className="font-medium">
                        {item.skill.name}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        {item.skill.category ?? 'General skill'}
                      </p>
                    </div>

                    <div className="text-right">
                      <p className={`text-xs ${
                        item.is_required
                          ? 'text-blue-400'
                          : 'text-slate-400'
                      }`}>
                        {item.is_required ? 'Required' : 'Optional'}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        Importance weight: {item.weight}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </Panel>
          </>
        )}
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title="Career Explorer"
        description="Discover technology careers and understand the skills required for your next role."
      />

      <div className="mb-6 flex flex-wrap gap-3">
        <button
          type="button"
          onClick={() => setSavedOnly(false)}
          className={!savedOnly ? buttonClass : secondaryButtonClass}
        >
          <Compass size={16} />
          All careers
        </button>

        <button
          type="button"
          onClick={() => setSavedOnly(true)}
          className={savedOnly ? buttonClass : secondaryButtonClass}
        >
          <Bookmark size={16} />
          Saved careers ({bookmarks.data?.length ?? 0})
        </button>
      </div>

      {!savedOnly && (
        <form
          onSubmit={handleSearch}
          className="mb-6 grid gap-3 lg:grid-cols-[2fr_1fr_1fr_auto]"
        >
          <input
            aria-label="Search careers"
            value={searchInput}
            maxLength={100}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder="Search careers..."
            className={inputClass}
          />

          <select
            aria-label="Career category"
            value={category}
            onChange={(e) => {
              setCategory(e.target.value)
              setPage(1)
            }}
            className={inputClass}
          >
            <option value="">All categories</option>
            {categories.data?.map((item) => (
              <option key={item} value={item}>{item}</option>
            ))}
          </select>

          <input
            aria-label="Filter by skill"
            value={skill}
            maxLength={150}
            onChange={(e) => {
              setSkill(e.target.value)
              setPage(1)
            }}
            placeholder="Filter by skill"
            className={inputClass}
          />

          <button className={buttonClass}>
            <Search size={18} />
            Search
          </button>
        </form>
      )}

      {activeQuery.isPending && <LoadingState />}
      {activeQuery.isError && <ErrorState error={activeQuery.error} />}
      {bookmarks.isError && !savedOnly && (
        <ErrorState error={bookmarks.error} />
      )}

      {activeQuery.isSuccess && items.length === 0 && (
        <EmptyState message={
          savedOnly
            ? 'You have not saved any careers yet.'
            : 'No careers match your search.'
        } />
      )}

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
        {items.map((career) => (
          <article
            key={career.id}
            className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900 p-6"
          >
            <div className="mb-5 flex items-center justify-between">
              <div className="rounded-xl bg-blue-500/10 p-3">
                <Compass size={24} className="text-blue-400" />
              </div>

              <button
                type="button"
                aria-label={
                  savedIds.has(career.id)
                    ? 'Remove bookmark'
                    : 'Save career'
                }
                disabled={bookmarkMutation.isPending || !bookmarks.isSuccess}
                onClick={() => toggleBookmark(career)}
                className="rounded-lg p-2 text-blue-400 hover:bg-slate-800 disabled:opacity-50"
              >
                <Bookmark
                  size={21}
                  fill={savedIds.has(career.id) ? 'currentColor' : 'none'}
                />
              </button>
            </div>

            <p className="text-xs font-medium text-blue-400">
              {career.category}
            </p>

            <h3 className="mt-2 text-xl font-semibold">
              {career.title}
            </h3>

            <p className="my-4 line-clamp-4 text-sm leading-relaxed text-slate-400">
              {career.description}
            </p>

            <button
              type="button"
              onClick={() => setSelected(career.slug)}
              className="mt-auto flex items-center justify-between border-t border-slate-800 pt-4 text-sm font-medium text-blue-400"
            >
              Explore career
              <ArrowRight size={17} />
            </button>
          </article>
        ))}
      </div>

      {!savedOnly && careers.data && (
        <div className="mt-8 flex flex-wrap items-center justify-between gap-4">
          <p className="text-sm text-slate-400">
            {careers.data.total} careers found
          </p>

          <div className="flex items-center gap-3">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
              className={secondaryButtonClass}
            >
              Previous
            </button>

            <span className="text-sm">
              {page} / {Math.max(1, careers.data.total_pages)}
            </span>

            <button
              type="button"
              disabled={page >= careers.data.total_pages}
              onClick={() => setPage((p) => p + 1)}
              className={secondaryButtonClass}
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
