import { useState } from 'react'
import type { FormEvent } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'

import {
  Sparkles,
  Send,
  User,
  Trash2,
  ShieldCheck,
  Copy,
  AlertTriangle,
} from 'lucide-react'

import { toast } from 'sonner'

import { intelligenceApi } from '../intelligence/api'

import type {
  CopilotMode,
  CopilotRequest,
  CopilotResponse,
} from '../intelligence/api'

import { parseSkills } from '../skills/api'
import { MarkdownRenderer } from '../../components/shared/MarkdownRenderer'

import {
  PageHeader,
  Panel,
  ErrorState,
  LoadingState,
  SkillTags,
  Score,
  TextList,
  inputClass,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

interface ConversationEntry {
  id: number
  question: string
  response: CopilotResponse
}

const modes: { value: CopilotMode; label: string }[] = [
  { value: 'general', label: 'General guidance' },
  { value: 'career', label: 'Career planning' },
  { value: 'skills', label: 'Skill development' },
  { value: 'resume', label: 'Resume guidance' },
  { value: 'interview', label: 'Interview preparation' },
  { value: 'portfolio', label: 'Portfolio development' },
  { value: 'learning', label: 'Learning guidance' },
]

const suggestions = [
  'How can I prepare for a software developer role?',
  'Which skills should I learn for machine learning?',
  'How can I improve my technical portfolio?',
  'How should I prepare for a technical interview?',
]

export function CopilotPage() {
  const [question, setQuestion] = useState('')
  const [mode, setMode] = useState<CopilotMode>('general')
  const [career, setCareer] = useState('')
  const [existing, setExisting] = useState('')
  const [required, setRequired] = useState('')
  const [allowExternal, setAllowExternal] = useState(false)

  const [conversation, setConversation] =
    useState<ConversationEntry[]>([])

  const status = useQuery({
    queryKey: ['copilot', 'status'],
    queryFn: intelligenceApi.copilotStatus,
  })

  const externalAvailable =
    !status.isError &&
    status.data?.active_provider === 'groq' &&
    status.data?.external_ai_configured === true

  const chat = useMutation({
    mutationFn: (payload: CopilotRequest) => {
      if (payload.mode === 'skills') {
        return intelligenceApi.skillAdvice(payload)
      }

      if (payload.mode === 'interview') {
        return intelligenceApi.interviewFeedback(payload)
      }

      return intelligenceApi.chat(payload)
    },

    onSuccess: (response, variables) => {
      setConversation((previous) => [
        ...previous,
        {
          id: Date.now(),
          question: variables.question,
          response,
        },
      ])

      setQuestion('')
    },
  })

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (
      chat.isPending ||
      !question.trim() ||
      parseSkills(existing).length > 100 ||
      parseSkills(required).length > 100
    ) {
      return
    }

    chat.mutate({
      question: question.trim(),
      target_career: career.trim() || undefined,
      existing_skills: parseSkills(existing),
      required_skills: parseSkills(required),
      mode,
      allow_external_ai: externalAvailable && allowExternal,
    })
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Career Copilot"
        description="Receive personalized career guidance, skill recommendations and technical preparation advice."
      />

      <Panel title="Guidance provider">
        {status.isPending && <LoadingState />}
        {status.isError && <ErrorState error={status.error} />}

        {status.data && (
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <ShieldCheck className="text-emerald-400" />

              <div>
                <p className="font-medium">
                  Provider: {status.data.active_provider}
                </p>

                <p className="mt-1 text-xs text-slate-400">
                  {externalAvailable
                    ? 'External AI is configured'
                    : 'External AI is not active or unavailable'}
                </p>

                {status.data.model && (
                  <p className="mt-1 text-xs text-slate-400">
                    Model: {status.data.model}
                  </p>
                )}
              </div>
            </div>

            <label className="flex items-start gap-3 rounded-xl border border-slate-700 p-4">
              <input
                type="checkbox"
                checked={allowExternal && externalAvailable}
                disabled={!externalAvailable || chat.isPending}
                onChange={(e) => setAllowExternal(e.target.checked)}
                className="mt-1"
              />

              <div>
                <p className="text-sm font-medium">
                  Allow external generative AI
                </p>

                <p className="mt-2 text-xs leading-relaxed text-slate-400">
                  Enabling this may send your question, target career
                  and entered skills to an external AI provider.
                  Do not include confidential or sensitive information.
                </p>
              </div>
            </label>
          </div>
        )}
      </Panel>

      <Panel title="Personalize your guidance">
        <fieldset disabled={chat.isPending} className="space-y-5">
          <div className="grid gap-4 md:grid-cols-2">
            <label className="block space-y-2">
              <span className="text-sm">Guidance mode</span>

              <select
                value={mode}
                onChange={(e) =>
                  setMode(e.target.value as CopilotMode)
                }
                className={inputClass}
              >
                {modes.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="block space-y-2">
              <span className="text-sm">Target career (optional)</span>

              <input
                value={career}
                maxLength={150}
                onChange={(e) => setCareer(e.target.value)}
                placeholder="Machine Learning Engineer"
                className={inputClass}
              />
            </label>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <label className="block space-y-2">
              <span className="text-sm">Existing skills</span>

              <textarea
                rows={3}
                value={existing}
                onChange={(e) => setExisting(e.target.value)}
                placeholder="Python, Git, React..."
                className={inputClass}
              />
            </label>

            <label className="block space-y-2">
              <span className="text-sm">Required skills for target career</span>

              <textarea
                rows={3}
                value={required}
                onChange={(e) => setRequired(e.target.value)}
                placeholder="Python, SQL, Git, FastAPI, Docker..."
                className={inputClass}
              />
              <span className="block text-xs leading-relaxed text-slate-400">
                Enter all required skills, including those you already have,
                not just the skills you need to develop.
              </span>
            </label>
          </div>
        </fieldset>
      </Panel>

      <Panel>
        <div className="mb-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Sparkles className="text-blue-400" />
            <h3 className="font-semibold">Career guidance</h3>
          </div>

          <button
            type="button"
            disabled={chat.isPending || !conversation.length}
            onClick={() => {
              setConversation([])
              chat.reset()
            }}
            className={secondaryButtonClass}
          >
            <Trash2 size={16} />
            Clear
          </button>
        </div>

        {!conversation.length && (
          <div className="mb-6 grid gap-3 md:grid-cols-2">
            {suggestions.map((item) => (
              <button
                type="button"
                key={item}
                disabled={chat.isPending}
                onClick={() => setQuestion(item)}
                className="rounded-xl border border-slate-700 bg-slate-950 p-4 text-left text-sm text-slate-300 hover:border-blue-500"
              >
                {item}
              </button>
            ))}
          </div>
        )}

        <div className="space-y-6">
          {conversation.map((entry) => (
            <article key={entry.id} className="space-y-4">
              <div className="flex justify-end gap-3">
                <div className="max-w-[85%] whitespace-pre-wrap rounded-2xl bg-blue-600 p-4 text-sm">
                  {entry.question}
                </div>

                <User size={21} className="mt-2 shrink-0 text-blue-400" />
              </div>

              <div className="flex items-start gap-3">
                <Sparkles
                  size={22}
                  className="mt-2 shrink-0 text-blue-400"
                />

                <div className="min-w-0 flex-1 space-y-5 rounded-2xl border border-slate-800 bg-slate-950 p-5">
                  <p className="text-xs font-medium text-blue-400">
                    {entry.response.ai_generated
                      ? 'AI-generated guidance'
                      : 'Local guidance'}
                    {' | '}{entry.response.provider}
                    {entry.response.ai_generated && entry.response.model && (
                      <span className="ml-2 text-slate-400">
                        {entry.response.model}
                      </span>
                    )}
                  </p>

                  {entry.response.ai_generated && entry.response.truncated === true && (
                    <div
                      role="status"
                      className="flex items-start gap-3 rounded-xl border border-amber-700/60 bg-amber-950/30 p-4"
                    >
                      <AlertTriangle
                        size={20}
                        aria-hidden="true"
                        className="mt-0.5 shrink-0 text-amber-400"
                      />
                      <div className="min-w-0 space-y-1">
                        <p className="text-sm font-semibold text-amber-300">
                          Response may be incomplete
                        </p>
                        <p className="text-xs leading-relaxed text-slate-300">
                          The AI reached its generation or output limit.
                          Ask a shorter or more focused question for further guidance.
                        </p>
                      </div>
                    </div>
                  )}

                  <MarkdownRenderer content={entry.response.answer} />

                  <div className="flex justify-end">
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          await navigator.clipboard.writeText(
                            entry.response.answer
                          )

                          toast.success('Response copied')
                        } catch {
                          toast.error('Unable to copy response')
                        }
                      }}
                      className="inline-flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-400 transition-colors hover:border-blue-500 hover:text-blue-400"
                    >
                      <Copy size={14} />
                      Copy response
                    </button>
                  </div>

                  {entry.response.readiness_percent != null && (
                    <div className="space-y-2">
                      <Score
                        label="Reported skill overlap"
                        value={entry.response.readiness_percent}
                      />

                      <p className="text-xs leading-relaxed text-slate-500">
                        Calculated from your reported skills and supplied
                        career requirements. This score does not measure
                        professional proficiency or employment probability.
                      </p>
                    </div>
                  )}

                  {!!entry.response.matched_skills?.length && (
                    <div>
                      <p className="mb-3 text-sm font-medium">
                        Matched skills
                      </p>

                      <SkillTags
                        skills={entry.response.matched_skills}
                        tone="green"
                      />
                    </div>
                  )}

                  {!!entry.response.missing_skills?.length && (
                    <div>
                      <p className="mb-3 text-sm font-medium">
                        Skills to develop
                      </p>

                      <SkillTags
                        skills={entry.response.missing_skills}
                        tone="red"
                      />
                    </div>
                  )}

                  {!!entry.response.recommendations?.length && (
                    <TextList items={entry.response.recommendations} />
                  )}

                  {!!entry.response.warnings?.length && (
                    <div className="border-t border-slate-800 pt-4">
                      <TextList items={entry.response.warnings} />
                    </div>
                  )}
                </div>
              </div>
            </article>
          ))}
        </div>

        {chat.isPending && <LoadingState />}
        {chat.isError && <ErrorState error={chat.error} />}

        <form onSubmit={submit} className="mt-6 space-y-3">
          <textarea
            aria-label="Career guidance question"
            rows={4}
            maxLength={4000}
            value={question}
            disabled={chat.isPending}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a career-related question..."
            className={inputClass}
          />

          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-slate-500">
              {question.length}/4000 characters
            </span>

            <button
              type="submit"
              disabled={
                chat.isPending ||
                !question.trim() ||
                parseSkills(existing).length > 100 ||
                parseSkills(required).length > 100
              }
              className={buttonClass}
            >
              <Send size={16} />
              {chat.isPending ? 'Processing...' : 'Send question'}
            </button>
          </div>
        </form>

        <p className="mt-5 text-xs leading-relaxed text-slate-500">
          Guidance may be incomplete or inaccurate.
          Verify important information independently.
          Each request is evaluated separately.
          Conversation history is retained only in this page session.
        </p>
      </Panel>
    </div>
  )
}
