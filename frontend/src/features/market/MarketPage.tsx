import { useMutation } from '@tanstack/react-query'

import { employmentApi } from '../employment/api'
import { SearchForm } from '../employment/SearchForm'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  TextList,
} from '../../components/ui/Common'

function Distribution({
  items,
}: {
  items: { name: string; count: number }[]
}) {
  const max = Math.max(1, ...items.map((item) => item.count))

  if (!items.length) {
    return <EmptyState message="No distribution data available." />
  }

  return (
    <div className="space-y-4">
      {items.map((item, index) => (
        <div key={index}>
          <div className="mb-2 flex justify-between gap-3 text-sm">
            <span>{item.name}</span>
            <span className="text-slate-400">{item.count}</span>
          </div>

          <div className="h-2 overflow-hidden rounded-full bg-slate-800">
            <div
              className="h-full rounded-full bg-blue-500"
              style={{ width: `${item.count / max * 100}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  )
}

export function MarketPage() {
  const analysis = useMutation({
    mutationFn: employmentApi.market,
  })

  const result = analysis.data

  return (
    <div className="space-y-6">
      <PageHeader
        title="Market Intelligence"
        description="Understand skill demand, employment patterns and salary information from the analysed opportunity dataset."
      />

      <Panel title="Configure market analysis">
        <SearchForm
          pending={analysis.isPending}
          onSubmit={(payload) => analysis.mutate(payload)}
          label="Analyse market"
        />
      </Panel>

      {analysis.isPending && <LoadingState />}
      {analysis.isError && <ErrorState error={analysis.error} />}

      {result && (
        <>
          <Panel title="Data source and coverage">
            <div className="grid gap-4 md:grid-cols-3">
              <div>
                <p className="text-sm text-slate-400">Provider</p>
                <p className="mt-2 text-xl font-semibold">
                  {result.provider}
                </p>
              </div>

              <div>
                <p className="text-sm text-slate-400">Analysed opportunities</p>
                <p className="mt-2 text-3xl font-bold">
                  {result.analyzed_opportunities}
                </p>
              </div>

              <div>
                <p className="text-sm text-slate-400">Total search results</p>
                <p className="mt-2 text-3xl font-bold">
                  {result.total_search_results}
                </p>
              </div>
            </div>

            <div className={`mt-5 rounded-xl border p-4 text-sm ${
              result.is_demo
                ? 'border-amber-500/30 bg-amber-500/10 text-amber-300'
                : 'border-blue-500/30 bg-blue-500/10 text-blue-300'
            }`}>
              {result.is_demo
                ? 'Demonstration dataset. These figures do not represent live market conditions.'
                : 'Provider-sourced data. Results describe the analysed sample, not the entire employment market.'}
            </div>
          </Panel>

          <Panel title="Top demanded skills">
            {!result.top_skills.length && (
              <EmptyState message="No skill demand information available." />
            )}

            <div className="space-y-5">
              {result.top_skills.map((item) => (
                <div key={item.skill}>
                  <div className="mb-2 flex justify-between gap-3 text-sm">
                    <span>{item.skill}</span>
                    <span className="text-slate-400">
                      {item.mentions} mentions | {item.demand_percent.toFixed(1)}%
                    </span>
                  </div>

                  <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                    <div
                      className="h-full rounded-full bg-blue-500"
                      style={{
                        width: `${Math.max(0, Math.min(100, item.demand_percent))}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </Panel>

          <div className="grid gap-5 lg:grid-cols-2">
            <Panel title="Opportunity locations">
              <Distribution items={result.locations} />
            </Panel>

            <Panel title="Employment types">
              <Distribution items={result.employment_types} />
            </Panel>
          </div>

          <Panel title="Reported salary statistics">
            {!result.salary_summaries.length && (
              <EmptyState message="No salary information is available in this sample." />
            )}

            <div className="space-y-5">
              {result.salary_summaries.map((item) => (
                <article
                  key={item.currency}
                  className="rounded-xl border border-slate-800 bg-slate-950 p-5"
                >
                  <h3 className="font-semibold">{item.currency}</h3>

                  <div className="mt-5 grid gap-4 sm:grid-cols-2">
                    {[
                      ['Average midpoint', item.average_midpoint],
                      ['Median midpoint', item.median_midpoint],
                      ['Minimum reported', item.minimum_reported],
                      ['Maximum reported', item.maximum_reported],
                    ].map(([label, value]) => (
                      <div key={label}>
                        <p className="text-xs text-slate-400">{label}</p>
                        <p className="mt-2 text-xl font-bold">
                          {item.currency} {value.toLocaleString()}
                        </p>
                      </div>
                    ))}
                  </div>

                  <p className="mt-5 text-xs text-slate-500">
                    {item.observations} observations |
                    {' '}{item.predicted_observations} predicted observations
                  </p>
                </article>
              ))}
            </div>

            <p className="mt-4 text-xs text-slate-500">
              Figures retain the provider's original currency and reporting basis.
              They are not guaranteed salaries.
            </p>
          </Panel>

          {!!result.warnings?.length && (
            <Panel title="Data limitations">
              <TextList items={result.warnings} />
            </Panel>
          )}
        </>
      )}
    </div>
  )
}
