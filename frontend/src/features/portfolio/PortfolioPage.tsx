import { useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation } from '@tanstack/react-query'

import {
  Code,
  Star,
  GitFork,
  Archive,
  ExternalLink,
  Search,
  FolderGit2,
} from 'lucide-react'

import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
} from 'recharts'

import { intelligenceApi } from '../intelligence/api'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  TextList,
  SkillTags,
  Score,
  inputClass,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

const colors = [
  '#3b82f6',
  '#8b5cf6',
  '#10b981',
  '#f59e0b',
  '#ec4899',
  '#06b6d4',
  '#f97316',
  '#64748b',
]

function githubUrl(value: string): string | undefined {
  try {
    const url = new URL(value)

    if (
      url.protocol === 'https:' &&
      url.hostname === 'github.com'
    ) {
      return url.href
    }
  } catch {
    return undefined
  }

  return undefined
}

export function PortfolioPage() {
  const [username, setUsername] = useState('')
  const [limit, setLimit] = useState(30)
  const [repositorySearch, setRepositorySearch] = useState('')

  const analysis = useMutation({
    mutationFn: ({
      name,
      max,
    }: {
      name: string
      max: number
    }) => intelligenceApi.analyzePortfolio(name, max),
  })

  const validUsername =
    /^[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?$/
      .test(username.trim()) &&
    !username.includes('--')

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (
      analysis.isPending ||
      !validUsername ||
      !Number.isInteger(limit) ||
      limit < 1 ||
      limit > 100
    ) return

    setRepositorySearch('')

    analysis.mutate({
      name: username.trim(),
      max: limit,
    })
  }

  const result = analysis.data

  const repositories = (result?.repositories ?? [])
    .filter((item) =>
      `${item.name} ${item.language ?? ''} ${item.description ?? ''}`
        .toLowerCase()
        .includes(repositorySearch.trim().toLowerCase())
    )

  return (
    <div className="space-y-6">
      <PageHeader
        title="GitHub Portfolio Analyser"
        description="Analyse public GitHub repositories, understand your technology portfolio and identify opportunities for improvement."
      />

      <Panel title="Analyse a GitHub profile">
        <form onSubmit={submit} className="space-y-5">
          <fieldset disabled={analysis.isPending} className="space-y-5">
            <div className="grid gap-4 md:grid-cols-2">
              <label className="block space-y-2">
                <span className="text-sm">GitHub username</span>

                <input
                  value={username}
                  maxLength={39}
                  required
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="Enter a public GitHub username"
                  className={inputClass}
                />
              </label>

              <label className="block space-y-2">
                <span className="text-sm">
                  Maximum repositories to analyse
                </span>

                <input
                  type="number"
                  min={1}
                  max={100}
                  step={1}
                  value={limit}
                  onChange={(e) => setLimit(Number(e.target.value))}
                  className={inputClass}
                />
              </label>
            </div>

            {!!username && !validUsername && (
              <p className="text-xs text-amber-400">
                Enter a valid GitHub username, not a profile URL.
              </p>
            )}

            <button
              type="submit"
              disabled={
                analysis.isPending ||
                !validUsername ||
                !Number.isInteger(limit) ||
                limit < 1 ||
                limit > 100
              }
              className={buttonClass}
            >
              <Code size={18} />
              {analysis.isPending
                ? 'Analysing...'
                : 'Analyse portfolio'}
            </button>
          </fieldset>
        </form>

        <p className="mt-4 text-xs text-slate-500">
          Only public repository metadata is analysed.
          Private repositories and source-code quality are not evaluated.
        </p>
      </Panel>

      {analysis.isPending && <LoadingState />}
      {analysis.isError && <ErrorState error={analysis.error} />}

      {result && (
        <>
          <Panel>
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <div className="rounded-2xl bg-blue-500/10 p-4">
                  <Code size={30} className="text-blue-400" />
                </div>

                <div>
                  <p className="text-xs text-slate-400">Analysed profile</p>

                  <h2 className="mt-1 text-2xl font-bold">
                    {result.username}
                  </h2>
                </div>
              </div>

              <a
                href={`https://github.com/${encodeURIComponent(result.username)}`}
                target="_blank"
                rel="noopener noreferrer"
                className={secondaryButtonClass}
              >
                View GitHub profile
                <ExternalLink size={15} />
              </a>
            </div>
          </Panel>

          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
            {[
              {
                label: 'Repositories',
                value: result.analyzed_repositories,
                Icon: FolderGit2,
              },
              {
                label: 'Original',
                value: result.original_repositories,
                Icon: Code,
              },
              {
                label: 'Forked',
                value: result.forked_repositories,
                Icon: GitFork,
              },
              {
                label: 'Archived',
                value: result.archived_repositories,
                Icon: Archive,
              },
              {
                label: 'Total stars',
                value: result.total_stars,
                Icon: Star,
              },
            ].map(({ label, value, Icon }) => (
              <Panel key={label}>
                <Icon className="mb-4 text-blue-400" size={23} />

                <p className="text-sm text-slate-400">{label}</p>

                <p className="mt-3 text-3xl font-bold">
                  {value}
                </p>
              </Panel>
            ))}
          </div>

          <div className="grid gap-5 xl:grid-cols-2">
            <Panel title="Programming language distribution">
              {!result.languages.length ? (
                <EmptyState message="No language data available." />
              ) : (
                <>
                  <div className="h-80 min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={result.languages}
                          dataKey="repositories"
                          nameKey="language"
                          innerRadius={65}
                          outerRadius={100}
                          paddingAngle={3}
                          stroke="none"
                        >
                          {result.languages.map((item, index) => (
                            <Cell
                              key={item.language}
                              fill={colors[index % colors.length]}
                            />
                          ))}
                        </Pie>

                        <Tooltip
                          contentStyle={{
                            backgroundColor: '#0f172a',
                            border: '1px solid #334155',
                            borderRadius: '12px',
                          }}
                          itemStyle={{ color: '#e2e8f0' }}
                        />

                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>

                  <div className="space-y-3">
                    {result.languages.map((item) => (
                      <div
                        key={item.language}
                        className="flex justify-between gap-3 text-sm"
                      >
                        <span>{item.language}</span>

                        <span className="text-slate-400">
                          {item.repositories} repos |
                          {' '}{item.percentage.toFixed(1)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </>
              )}

              <p className="mt-4 text-xs text-slate-500">
                Distribution is based on repository counts,
                not the number of lines of source code.
              </p>
            </Panel>

            <Panel title="Portfolio metadata indicators">
              <div className="space-y-8">
                <Score
                  label="Description coverage"
                  value={result.description_coverage_percent}
                />

                <Score
                  label="Licence coverage"
                  value={result.license_coverage_percent}
                />

                <Score
                  label="Topic coverage"
                  value={result.topic_coverage_percent}
                />
              </div>

              <p className="mt-6 text-xs text-slate-500">
                These indicators describe available repository metadata.
                They are not measures of programming ability.
              </p>
            </Panel>
          </div>

          <Panel title="Portfolio recommendations">
            <TextList items={result.recommendations} />
          </Panel>

          <Panel title="Repository inventory">
            <div className="mb-5 flex items-center gap-3">
              <Search size={20} className="shrink-0 text-slate-400" />

              <input
                aria-label="Search repositories"
                value={repositorySearch}
                onChange={(e) => setRepositorySearch(e.target.value)}
                placeholder="Search repositories or languages..."
                className={inputClass}
              />
            </div>

            {!repositories.length && (
              <EmptyState message="No matching repositories." />
            )}

            <div className="grid gap-4 lg:grid-cols-2">
              {repositories.map((item) => {
                const url = githubUrl(item.url)

                return (
                  <article
                    key={item.name}
                    className="space-y-4 rounded-xl border border-slate-800 bg-slate-950 p-5"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <h3 className="break-all font-semibold">
                        {item.name}
                      </h3>

                      {url && (
                        <a
                          href={url}
                          target="_blank"
                          rel="noopener noreferrer"
                          aria-label={`Open ${item.name}`}
                          className="text-blue-400"
                        >
                          <ExternalLink size={18} />
                        </a>
                      )}
                    </div>

                    <p className="text-sm leading-relaxed text-slate-400">
                      {item.description || 'No description available.'}
                    </p>

                    <div className="flex flex-wrap gap-4 text-xs text-slate-400">
                      <span>{item.language ?? 'Language unspecified'}</span>

                      <span className="flex items-center gap-1">
                        <Star size={14} />
                        {item.stars ?? 0}
                      </span>

                      <span className="flex items-center gap-1">
                        <GitFork size={14} />
                        {item.forks ?? 0}
                      </span>
                    </div>

                    <div className="flex flex-wrap gap-2 text-xs">
                      <span className="rounded-md bg-slate-800 px-2 py-1">
                        {item.is_fork ? 'Forked' : 'Original'}
                      </span>

                      <span className="rounded-md bg-slate-800 px-2 py-1">
                        {item.has_license
                          ? 'Licence available'
                          : 'No licence detected'}
                      </span>

                      {item.archived && (
                        <span className="rounded-md bg-amber-500/10 px-2 py-1 text-amber-400">
                          Archived
                        </span>
                      )}
                    </div>

                    <SkillTags skills={item.topics ?? []} />
                  </article>
                )
              })}
            </div>
          </Panel>

          {!!result.warnings?.length && (
            <Panel title="Analysis limitations">
              <TextList items={result.warnings} />
            </Panel>
          )}
        </>
      )}
    </div>
  )
}
