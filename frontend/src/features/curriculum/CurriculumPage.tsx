import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { BookOpen, Clock, ArrowLeft } from 'lucide-react'

import { developmentApi } from '../development/api'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  SkillTags,
  TextList,
  inputClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

export function CurriculumPage() {
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState('')

  const curriculum = useQuery({
    queryKey: ['learning', 'curriculum'],
    queryFn: developmentApi.curriculum,
  })

  const detail = useQuery({
    queryKey: ['learning', 'curriculum', selected],
    queryFn: () => developmentApi.curriculumDetail(selected),
    enabled: !!selected,
  })

  const items = (curriculum.data ?? []).filter((item) =>
    item.skill.toLowerCase().includes(search.toLowerCase().trim())
  )

  if (selected) {
    return (
      <div className="space-y-6">
        <button
          type="button"
          onClick={() => setSelected('')}
          className={secondaryButtonClass}
        >
          <ArrowLeft size={16} />
          Back to curriculum
        </button>

        {detail.isPending && <LoadingState />}
        {detail.isError && <ErrorState error={detail.error} />}

        {detail.data && (
          <>
            <Panel>
              <BookOpen size={30} className="mb-4 text-blue-400" />
              <h2 className="text-3xl font-bold">{detail.data.skill}</h2>
              <p className="mt-3 text-slate-400">
                Estimated learning time: {detail.data.estimated_hours} hours
              </p>
              <p className="mt-2 text-xs text-blue-400">
                {detail.data.is_curated
                  ? 'Curated curriculum'
                  : 'General learning guidance'}
              </p>
            </Panel>

            <Panel title="Prerequisites">
              <SkillTags skills={detail.data.prerequisites} />
            </Panel>

            <Panel title="Learning topics">
              <TextList items={detail.data.topics} />
            </Panel>

            <Panel title="Practical project">
              <p className="leading-relaxed text-slate-300">
                {detail.data.practical_project}
              </p>
            </Panel>

            <Panel title="Recommended resource">
              <p className="break-all text-sm text-blue-300">
                {detail.data.recommended_resource}
              </p>
            </Panel>
          </>
        )}
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Curriculum Lab"
        description="Discover structured learning curricula and practical projects for technical skills."
      />

      <input
        aria-label="Search curriculum"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        placeholder="Search skills..."
        className={inputClass}
      />

      {curriculum.isPending && <LoadingState />}
      {curriculum.isError && <ErrorState error={curriculum.error} />}

      {curriculum.isSuccess && !items.length && (
        <EmptyState message="No curricula match your search." />
      )}

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
        {items.map((item) => (
          <button
            type="button"
            key={item.skill}
            onClick={() => setSelected(item.skill)}
            className="rounded-2xl border border-slate-800 bg-slate-900 p-6 text-left transition hover:border-blue-500/50"
          >
            <BookOpen className="mb-5 text-blue-400" size={28} />

            <h3 className="text-lg font-semibold">{item.skill}</h3>

            <div className="mt-4 flex items-center gap-2 text-sm text-slate-400">
              <Clock size={16} />
              {item.estimated_hours} hours
            </div>

            <p className="mt-3 text-sm text-slate-400">
              {item.topics.length} learning topics
            </p>

            <p className="mt-4 text-xs text-blue-400">
              {item.is_curated
                ? 'Curated curriculum'
                : 'General curriculum'}
            </p>

            <p className="mt-5 border-t border-slate-800 pt-4 text-sm font-medium text-blue-400">
              Explore curriculum
            </p>
          </button>
        ))}
      </div>
    </div>
  )
}
