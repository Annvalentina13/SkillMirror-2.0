import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Brain, Target } from 'lucide-react'

import { skillsApi, parseSkills } from './api'
import { careerApi } from '../careers/api'

import {
  PageHeader,
  Panel,
  ErrorState,
  LoadingState,
  SkillTags,
  Score,
  inputClass,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

export function SkillIntelligencePage() {
  const [text, setText] = useState('')
  const [existing, setExisting] = useState('')
  const [required, setRequired] = useState('')
  const [careerSlug, setCareerSlug] = useState('')

  const careers = useQuery({
    queryKey: ['skills', 'career-options'],
    queryFn: () => careerApi.search({
      page: 1,
      page_size: 100,
    }),
  })

  const selectedCareer = useQuery({
    queryKey: ['careers', 'detail', careerSlug],
    queryFn: () => careerApi.detail(careerSlug),
    enabled: !!careerSlug,
  })

  const extraction = useMutation({
    mutationFn: skillsApi.extract,
    onSuccess: (data) => {
      setExisting(data.skills.join(', '))
    },
  })

  const gap = useMutation({
    mutationFn: () => skillsApi.gap(
      parseSkills(existing),
      parseSkills(required)
    ),
  })

  const existingSkills = parseSkills(existing)
  const requiredSkills = parseSkills(required)

  return (
    <div className="space-y-6">

      <PageHeader
        title="Skill Intelligence"
        description="Extract your skills, inspect supporting evidence and discover what you need to learn next."
      />

      <Panel title="Automatic skill extraction">

        <label htmlFor="skill-text" className="mb-3 block text-sm text-slate-400">
          Describe your technical experience, projects or resume content.
        </label>

        <textarea
          id="skill-text"
          rows={7}
          maxLength={100000}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="I have experience building applications using Python, FastAPI, PostgreSQL and React..."
          className={inputClass}
        />

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <span className="text-xs text-slate-500">
            {text.length}/100000 characters
          </span>

          <button
            type="button"
            disabled={!text.trim() || extraction.isPending}
            onClick={() => extraction.mutate(text)}
            className={buttonClass}
          >
            <Brain size={18} />
            {extraction.isPending ? 'Extracting...' : 'Extract skills'}
          </button>
        </div>

        {extraction.isPending && <LoadingState />}

        {extraction.isError && (
          <div className="mt-4">
            <ErrorState error={extraction.error} />
          </div>
        )}

        {extraction.data && (
          <div className="mt-6 space-y-5 border-t border-slate-800 pt-6">
            <h3 className="font-semibold">
              {extraction.data.skills.length} skills identified
            </h3>

            <SkillTags skills={extraction.data.skills} tone="green" />

            <p className="text-xs text-slate-500">
              Taxonomy size: {extraction.data.taxonomy_size}
            </p>

            <details className="rounded-xl border border-slate-700 p-4">
              <summary className="cursor-pointer text-sm font-medium">
                View extraction evidence
              </summary>

              <div className="mt-4 space-y-2">
                {extraction.data.evidence.map((item, index) => (
                  <div
                    key={index}
                    className="rounded-lg bg-slate-950 p-3 text-sm"
                  >
                    <span className="font-medium text-blue-400">
                      {item.skill}
                    </span>
                    <span className="ml-3 text-slate-400">
                      Matched: {item.matched_alias}
                    </span>
                    <p className="mt-1 text-xs text-slate-500">
                      Text position: {item.start} - {item.end}
                    </p>
                  </div>
                ))}
              </div>
            </details>
          </div>
        )}

      </Panel>

      <Panel title="Career skill gap analysis">

        <div className="mb-6 space-y-3">
          <label htmlFor="target-career" className="text-sm font-medium">
            Load skill requirements from a career
          </label>

          <div className="flex flex-wrap gap-3">
            <select
              id="target-career"
              value={careerSlug}
              onChange={(e) => setCareerSlug(e.target.value)}
              className={inputClass}
            >
              <option value="">Select a target career</option>
              {careers.data?.items.map((career) => (
                <option key={career.id} value={career.slug}>
                  {career.title}
                </option>
              ))}
            </select>

            <button
              type="button"
              disabled={!selectedCareer.data}
              onClick={() => setRequired(
                selectedCareer.data!.skill_requirements
                  .filter((item) => item.is_required)
                  .map((item) => item.skill.name)
                  .join(', ')
              )}
              className={secondaryButtonClass}
            >
              Load required skills
            </button>
          </div>

          {selectedCareer.isError && (
            <ErrorState error={selectedCareer.error} />
          )}
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <div>
            <label htmlFor="existing-skills" className="mb-3 block text-sm font-medium">
              Your existing skills
            </label>

            <textarea
              id="existing-skills"
              rows={5}
              value={existing}
              onChange={(e) => setExisting(e.target.value)}
              placeholder="Python, SQL, React..."
              className={inputClass}
            />
          </div>

          <div>
            <label htmlFor="required-skills" className="mb-3 block text-sm font-medium">
              Required skills
            </label>

            <textarea
              id="required-skills"
              rows={5}
              value={required}
              onChange={(e) => setRequired(e.target.value)}
              placeholder="Python, Docker, Git..."
              className={inputClass}
            />
          </div>
        </div>

        <p className="mt-3 text-xs text-slate-500">
          Separate skills with commas or new lines. Maximum 300 skills per list.
        </p>

        <button
          type="button"
          disabled={
            gap.isPending ||
            !requiredSkills.length ||
            requiredSkills.length > 300 ||
            existingSkills.length > 300
          }
          onClick={() => gap.mutate()}
          className={`mt-5 ${buttonClass}`}
        >
          <Target size={18} />
          {gap.isPending ? 'Analysing...' : 'Analyse skill gap'}
        </button>

        {gap.isPending && <LoadingState />}
        {gap.isError && <div className="mt-4"><ErrorState error={gap.error} /></div>}

        {gap.data && (
          <div className="mt-6 space-y-6 border-t border-slate-800 pt-6">

            <Score
              label="Skill readiness"
              value={gap.data.readiness_percent}
            />

            <p className="text-sm text-slate-400">
              {gap.data.matched_count} of {gap.data.required_count} required skills matched.
            </p>

            <div className="grid gap-5 md:grid-cols-2">
              <div className="rounded-xl bg-slate-950 p-5">
                <h3 className="mb-4 font-semibold">
                  Matched skills
                </h3>
                <SkillTags skills={gap.data.matched} tone="green" />
              </div>

              <div className="rounded-xl bg-slate-950 p-5">
                <h3 className="mb-4 font-semibold">
                  Missing skills
                </h3>
                <SkillTags skills={gap.data.missing} tone="red" />
              </div>
            </div>

            <div>
              <h3 className="mb-4 font-semibold">
                Additional skills
              </h3>
              <SkillTags skills={gap.data.additional} />
            </div>

            <p className="text-xs leading-relaxed text-slate-500">
              This score measures skill matching against the selected requirements.
              It is not a prediction of employment success or professional competency.
            </p>

          </div>
        )}

      </Panel>

    </div>
  )
}
