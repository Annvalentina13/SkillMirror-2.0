import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Route, Clock, CalendarDays, BookOpen } from 'lucide-react'

import { developmentApi } from '../development/api'
import { careerApi } from '../careers/api'
import { parseSkills } from '../skills/api'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  SkillTags,
  Score,
  TextList,
  inputClass,
  buttonClass,
} from '../../components/ui/Common'

export function RoadmapPage() {
  const [mode, setMode] = useState<'career' | 'custom'>('career')
  const [slug, setSlug] = useState('')
  const [career, setCareer] = useState('')
  const [existing, setExisting] = useState('')
  const [required, setRequired] = useState('')
  const [hours, setHours] = useState(7)

  const careers = useQuery({
    queryKey: ['roadmap', 'careers'],
    queryFn: () => careerApi.search({
      page: 1,
      page_size: 100,
    }),
  })

  const generate = useMutation({
    mutationFn: () => mode === 'career'
      ? developmentApi.careerRoadmap(
          slug, parseSkills(existing), hours
        )
      : developmentApi.customRoadmap(
          career.trim(),
          parseSkills(existing),
          parseSkills(required),
          hours
        ),
  })

  const result = generate.data

  const invalid =
    hours < 1 ||
    hours > 40 ||
    !Number.isInteger(hours) ||
    parseSkills(existing).length > 300 ||
    (mode === 'career'
      ? !slug
      : !career.trim() ||
        !parseSkills(required).length ||
        parseSkills(required).length > 100)

  return (
    <div className="space-y-6">
      <PageHeader
        title="Learning Roadmap"
        description="Build a structured learning plan based on your career goals, existing skills and weekly availability."
      />

      <Panel title="Plan your learning journey">
        <fieldset disabled={generate.isPending} className="space-y-5">
          <label className="block space-y-2">
            <span className="text-sm font-medium">Roadmap type</span>
            <select
              value={mode}
              onChange={(e) =>
                setMode(e.target.value as 'career' | 'custom')
              }
              className={inputClass}
            >
              <option value="career">Career-based roadmap</option>
              <option value="custom">Custom skill roadmap</option>
            </select>
          </label>

          {mode === 'career' ? (
            <label className="block space-y-2">
              <span className="text-sm font-medium">Target career</span>
              <select
                value={slug}
                onChange={(e) => setSlug(e.target.value)}
                className={inputClass}
              >
                <option value="">Select your target career</option>
                {careers.data?.items.map((item) => (
                  <option key={item.id} value={item.slug}>
                    {item.title}
                  </option>
                ))}
              </select>
            </label>
          ) : (
            <>
              <label className="block space-y-2">
                <span className="text-sm font-medium">Career goal</span>
                <input
                  value={career}
                  maxLength={150}
                  onChange={(e) => setCareer(e.target.value)}
                  className={inputClass}
                  placeholder="Your target role"
                />
              </label>

              <label className="block space-y-2">
                <span className="text-sm font-medium">Required skills</span>
                <textarea
                  rows={3}
                  value={required}
                  onChange={(e) => setRequired(e.target.value)}
                  className={inputClass}
                  placeholder="Docker, Kubernetes, Linux..."
                />
              </label>
            </>
          )}

          {careers.isError && mode === 'career' && (
            <ErrorState error={careers.error} />
          )}

          <label className="block space-y-2">
            <span className="text-sm font-medium">Existing skills</span>
            <textarea
              rows={4}
              value={existing}
              onChange={(e) => setExisting(e.target.value)}
              placeholder="Python, Git, SQL..."
              className={inputClass}
            />
          </label>

          <label className="block space-y-2">
            <span className="text-sm font-medium">
              Weekly learning hours
            </span>
            <input
              type="number"
              min={1}
              max={40}
              step={1}
              value={hours}
              onChange={(e) => setHours(Number(e.target.value))}
              className={inputClass}
            />
          </label>

          <button
            type="button"
            disabled={invalid || generate.isPending}
            onClick={() => generate.mutate()}
            className={buttonClass}
          >
            <Route size={18} />
            {generate.isPending ? 'Generating...' : 'Generate roadmap'}
          </button>
        </fieldset>
      </Panel>

      {generate.isPending && <LoadingState />}
      {generate.isError && <ErrorState error={generate.error} />}

      {result && (
        <>
          <Panel title={`Your roadmap: ${result.career}`}>
            <Score
              label="Current skill readiness"
              value={result.readiness_percent}
            />
          </Panel>

          <div className="grid gap-4 md:grid-cols-3">
            <Panel>
              <CalendarDays className="mb-4 text-blue-400" />
              <p className="text-sm text-slate-400">Estimated duration</p>
              <p className="mt-2 text-3xl font-bold">
                {result.estimated_total_weeks} weeks
              </p>
            </Panel>
            <Panel>
              <Clock className="mb-4 text-blue-400" />
              <p className="text-sm text-slate-400">Learning time</p>
              <p className="mt-2 text-3xl font-bold">
                {result.estimated_total_hours} hours
              </p>
            </Panel>
            <Panel>
              <BookOpen className="mb-4 text-blue-400" />
              <p className="text-sm text-slate-400">Missing skills</p>
              <p className="mt-2 text-3xl font-bold">
                {result.missing_skills.length}
              </p>
            </Panel>
          </div>

          <Panel title="Skill gaps">
            <SkillTags skills={result.missing_skills} tone="red" />
          </Panel>

          <Panel title="Your learning timeline">
            {!result.roadmap.length && (
              <EmptyState message="No additional learning items were generated." />
            )}

            <div className="space-y-5">
              {result.roadmap.map((item, index) => (
                <article
                  key={`${item.skill}-${index}`}
                  className="relative border-l-2 border-blue-500/40 pl-6"
                >
                  <div className="rounded-xl border border-slate-800 bg-slate-950 p-5">
                    <p className="text-xs font-semibold text-blue-400">
                      STEP {item.order} - WEEKS {item.start_week} TO {item.end_week}
                    </p>

                    <h3 className="mt-2 text-xl font-semibold">
                      {item.skill}
                    </h3>

                    <p className="mt-2 text-sm text-slate-400">
                      {item.estimated_hours} hours
                      {item.is_prerequisite ? ' | Prerequisite' : ''}
                    </p>

                    <div className="mt-5 space-y-3">
                      <h4 className="text-sm font-medium">Topics to learn</h4>
                      <TextList items={item.topics} />

                      <h4 className="text-sm font-medium">Practical project</h4>
                      <p className="text-sm text-slate-400">
                        {item.practical_project}
                      </p>

                      <h4 className="text-sm font-medium">Learning resource</h4>
                      <p className="break-all text-sm text-blue-300">
                        {item.recommended_resource}
                      </p>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </Panel>

          {!!result.warnings?.length && (
            <Panel title="Planning limitations">
              <TextList items={result.warnings} />
            </Panel>
          )}

          <p className="text-xs text-slate-500">
            Estimated learning durations are planning guides, not guarantees
            of mastery or employment readiness.
          </p>
        </>
      )}
    </div>
  )
}
