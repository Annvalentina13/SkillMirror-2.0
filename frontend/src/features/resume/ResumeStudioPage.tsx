import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'

import {
  FileText,
  Upload,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react'

import { resumeApi } from './api'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  SkillTags,
  TextList,
  Score,
  inputClass,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

export function ResumeStudioPage() {
  const [mode, setMode] = useState<'text' | 'file'>('text')
  const [text, setText] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [targetSkills, setTargetSkills] = useState('')

  const evaluation = useMutation({
    mutationFn: async () => {
      if (mode === 'text') {
        return resumeApi.evaluate(text)
      }

      if (!file) {
        throw new Error('Please select a resume file.')
      }

      return resumeApi.upload(file, targetSkills.trim())
    },
  })

  const result = evaluation.data

  return (
    <div className="space-y-6">

      <PageHeader
        title="Resume Studio"
        description="Evaluate your resume, identify missing sections, extract technical skills and receive improvement recommendations."
      />

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          disabled={evaluation.isPending}
          onClick={() => {
            setMode('text')
            evaluation.reset()
          }}
          className={mode === 'text' ? buttonClass : secondaryButtonClass}
        >
          <FileText size={18} />
          Paste resume text
        </button>

        <button
          type="button"
          disabled={evaluation.isPending}
          onClick={() => {
            setMode('file')
            evaluation.reset()
          }}
          className={mode === 'file' ? buttonClass : secondaryButtonClass}
        >
          <Upload size={18} />
          Upload resume
        </button>
      </div>

      <Panel title="Resume input">

        {mode === 'text' ? (
          <>
            <label htmlFor="resume-text" className="mb-3 block text-sm text-slate-400">
              Paste your resume content below.
            </label>

            <textarea
              id="resume-text"
              rows={12}
              maxLength={100000}
              value={text}
              disabled={evaluation.isPending}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste your education, experience, skills and projects..."
              className={inputClass}
            />
          </>
        ) : (
          <div className="space-y-5">

            <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950 p-8 text-center">

              <Upload size={34} className="mx-auto mb-4 text-blue-400" />

              <label
                htmlFor="resume-file"
                className="mb-4 block font-medium"
              >
                Choose your resume
              </label>

              <input
                id="resume-file"
                type="file"
                accept=".pdf,.docx,.txt"
                disabled={evaluation.isPending}
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                className="max-w-full text-sm text-slate-400 file:mr-4 file:rounded-lg file:border-0 file:bg-blue-600 file:px-4 file:py-2 file:text-white"
              />

              {file && (
                <p className="mt-4 break-all text-sm text-blue-400">
                  {file.name} ({Math.ceil(file.size / 1024)} KB)
                </p>
              )}

            </div>

            <div>
              <label htmlFor="resume-target-skills" className="mb-3 block text-sm font-medium">
                Target skills (optional)
              </label>

              <input
                id="resume-target-skills"
                value={targetSkills}
                maxLength={5000}
                disabled={evaluation.isPending}
                onChange={(e) => setTargetSkills(e.target.value)}
                placeholder="Python, SQL, Docker..."
                className={inputClass}
              />
            </div>

          </div>
        )}

        <p className="mt-4 text-xs leading-relaxed text-slate-500">
          Use sample or redacted resume information during testing.
          Avoid uploading unnecessary sensitive personal details.
        </p>

        <button
          type="button"
          disabled={
            evaluation.isPending ||
            (mode === 'text' ? !text.trim() : !file)
          }
          onClick={() => evaluation.mutate()}
          className={`mt-5 ${buttonClass}`}
        >
          <FileText size={18} />
          {evaluation.isPending ? 'Evaluating...' : 'Evaluate resume'}
        </button>

      </Panel>

      {evaluation.isPending && <LoadingState />}

      {evaluation.isError && (
        <ErrorState error={evaluation.error} />
      )}

      {result && (
        <div className="space-y-6">

          <div className="grid gap-5 md:grid-cols-3">

            <div className="md:col-span-2">
              <Panel>
                <Score
                  label="Resume completeness"
                  value={result.completeness_percent}
                />
                <p className="mt-4 text-xs leading-relaxed text-slate-500">
                  This is a structural completeness indicator,
                  not an employer acceptance probability.
                </p>
              </Panel>
            </div>

            <Panel>
              <p className="text-sm text-slate-400">
                Word count
              </p>
              <p className="mt-3 text-4xl font-bold">
                {result.word_count}
              </p>
              <p className="mt-4 text-sm text-blue-400">
                {result.skills.length} skills detected
              </p>
            </Panel>

          </div>

          <Panel title="Detected resume sections">
            <div className="grid gap-3 md:grid-cols-2">
              {Object.entries(result.sections).map(([section, present]) => (
                <div
                  key={section}
                  className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-950 p-4"
                >
                  {present ? (
                    <CheckCircle2 size={20} className="text-emerald-400" />
                  ) : (
                    <AlertCircle size={20} className="text-amber-400" />
                  )}

                  <div>
                    <p className="text-sm font-medium capitalize">
                      {section.replace(/_/g, ' ')}
                    </p>
                    <p className={`mt-1 text-xs ${
                      present ? 'text-emerald-400' : 'text-amber-400'
                    }`}>
                      {present ? 'Detected' : 'Not detected'}
                    </p>
                  </div>

                </div>
              ))}
            </div>
          </Panel>

          <Panel title="Extracted technical skills">
            <SkillTags skills={result.skills} />
          </Panel>

          <Panel title="Improvement recommendations">
            <TextList items={result.recommendations} />
          </Panel>

          {result.skill_gap && (
            <Panel title="Target skill alignment">
              <Score
                label="Skill alignment"
                value={result.skill_gap.readiness_percent}
              />

              <div className="mt-6 grid gap-5 md:grid-cols-2">
                <div>
                  <h3 className="mb-3 font-medium">Matched skills</h3>
                  <SkillTags
                    skills={result.skill_gap.matched}
                    tone="green"
                  />
                </div>

                <div>
                  <h3 className="mb-3 font-medium">Missing skills</h3>
                  <SkillTags
                    skills={result.skill_gap.missing}
                    tone="red"
                  />
                </div>
              </div>
            </Panel>
          )}

          {!!result.warnings?.length && (
            <Panel title="Analysis limitations">
              <TextList items={result.warnings} />
            </Panel>
          )}

        </div>
      )}

    </div>
  )
}
