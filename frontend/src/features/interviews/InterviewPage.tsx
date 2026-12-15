import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { MessagesSquare, ArrowLeft, ArrowRight } from 'lucide-react'

import { developmentApi } from '../development/api'

import type {
  Difficulty,
  InterviewQuestion,
  InterviewFeedback,
} from '../development/api'

import { QuestionSetup } from '../development/QuestionSetup'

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
  secondaryButtonClass,
} from '../../components/ui/Common'

export function InterviewPage() {
  const [skills, setSkills] = useState('Python')
  const [difficulty, setDifficulty] = useState<Difficulty>('all')
  const [count, setCount] = useState(5)
  const [questions, setQuestions] = useState<InterviewQuestion[]>([])
  const [index, setIndex] = useState(0)

  const [answers, setAnswers] =
    useState<Record<string, string>>({})

  const [feedback, setFeedback] =
    useState<Record<string, InterviewFeedback>>({})

  const evaluate = useMutation({
    mutationFn: ({
      id,
      answer,
    }: {
      id: string
      answer: string
    }) => developmentApi.evaluateInterview(id, answer),

    onSuccess: (data) => {
      setFeedback((previous) => ({
        ...previous,
        [data.question_id]: data,
      }))
    },
  })

  const generate = useMutation({
    mutationFn: developmentApi.generateInterview,

    onSuccess: (data) => {
      setQuestions(data)
      setIndex(0)
      setAnswers({})
      setFeedback({})
      evaluate.reset()
    },
  })

  const current = questions[index]
  const currentFeedback = current ? feedback[current.id] : undefined
  const completed = Object.keys(feedback).length

  const average = completed
    ? Object.values(feedback).reduce(
        (sum, item) => sum + item.concept_coverage_percent,
        0
      ) / completed
    : 0

  return (
    <div className="space-y-6">
      <PageHeader
        title="Interview Lab"
        description="Practise technical interview questions and receive explainable feedback on your answers."
      />

      <Panel title="Configure interview practice">
        <QuestionSetup
          skills={skills}
          setSkills={setSkills}
          difficulty={difficulty}
          setDifficulty={setDifficulty}
          count={count}
          setCount={setCount}
          isPending={generate.isPending || evaluate.isPending}
          onGenerate={(payload) => {
            setQuestions([])
            setFeedback({})
            setAnswers({})
            setIndex(0)
            evaluate.reset()
            generate.mutate(payload)
          }}
          buttonLabel="Generate interview questions"
        />
      </Panel>

      {generate.isPending && <LoadingState />}
      {generate.isError && <ErrorState error={generate.error} />}

      {generate.isSuccess && generate.variables && (
        <Panel>
          <p role="status" className="text-sm text-slate-300">
            Requested: {generate.variables.count} | Generated: {questions.length}
          </p>
          {questions.length < generate.variables.count && (
            <p className="mt-2 text-sm text-amber-400">
              The question bank does not contain enough matching questions.
              Choose a smaller count, more skills, or a different difficulty.
            </p>
          )}
          {count !== generate.variables.count && (
            <p className="mt-2 text-sm text-slate-400">
              Your count has changed. Generate a new session to apply it.
            </p>
          )}
        </Panel>
      )}

      {generate.isSuccess && !questions.length && (
        <EmptyState message="No interview questions are available for this selection." />
      )}

      {current && (
        <>
          <Panel>
            <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
              <p className="text-sm font-medium text-blue-400">
                Question {index + 1} of {questions.length}
              </p>
              <p className="text-xs text-slate-400">
                {completed} evaluated
              </p>
            </div>

            <p className="text-xs uppercase text-slate-500">
              {current.skill} - {current.difficulty}
            </p>

            <h3 className="mt-4 text-xl font-semibold leading-relaxed">
              {current.prompt}
            </h3>

            <label className="mt-6 block space-y-3">
              <span className="text-sm font-medium">Your answer</span>

              <textarea
                rows={8}
                maxLength={10000}
                value={answers[current.id] ?? ''}
                disabled={evaluate.isPending || !!currentFeedback}
                onChange={(e) => setAnswers((previous) => ({
                  ...previous,
                  [current.id]: e.target.value,
                }))}
                placeholder="Explain your answer in your own words..."
                className={inputClass}
              />
            </label>

            <button
              type="button"
              disabled={
                evaluate.isPending ||
                !answers[current.id]?.trim() ||
                !!currentFeedback
              }
              onClick={() => evaluate.mutate({
                id: current.id,
                answer: answers[current.id],
              })}
              className={`mt-5 ${buttonClass}`}
            >
              <MessagesSquare size={18} />
              {evaluate.isPending ? 'Evaluating...' : 'Evaluate answer'}
            </button>
          </Panel>

          {evaluate.isError && <ErrorState error={evaluate.error} />}

          {currentFeedback && (
            <>
              <Panel title="Answer evaluation">
                <Score
                  label="Concept coverage"
                  value={currentFeedback.concept_coverage_percent}
                />

                <div className="mt-6 grid gap-6 md:grid-cols-2">
                  <div>
                    <h4 className="mb-3 font-medium">Matched concepts</h4>
                    <SkillTags
                      skills={currentFeedback.matched_concepts}
                      tone="green"
                    />
                  </div>

                  <div>
                    <h4 className="mb-3 font-medium">Missing concepts</h4>
                    <SkillTags
                      skills={currentFeedback.missing_concepts}
                      tone="red"
                    />
                  </div>
                </div>
              </Panel>

              <Panel title="Reference answer">
                <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-300">
                  {currentFeedback.reference_answer}
                </p>
              </Panel>

              <Panel title="Improvement recommendations">
                <TextList items={currentFeedback.recommendations} />
              </Panel>

              {!!currentFeedback.warnings.length && (
                <Panel title="Evaluation limitations">
                  <TextList items={currentFeedback.warnings} />
                </Panel>
              )}
            </>
          )}

          <div className="flex items-center justify-between">
            <button
              type="button"
              disabled={index === 0 || evaluate.isPending}
              onClick={() => {
                setIndex((previous) => previous - 1)
                evaluate.reset()
              }}
              className={secondaryButtonClass}
            >
              <ArrowLeft size={16} />
              Previous
            </button>

            <button
              type="button"
              disabled={
                index >= questions.length - 1 ||
                evaluate.isPending
              }
              onClick={() => {
                setIndex((previous) => previous + 1)
                evaluate.reset()
              }}
              className={secondaryButtonClass}
            >
              Next
              <ArrowRight size={16} />
            </button>
          </div>
        </>
      )}

      {completed > 0 && completed === questions.length && (
        <Panel title="Interview practice summary">
          <Score
            label="Average concept coverage"
            value={average}
          />
          <p className="mt-4 text-sm text-slate-400">
            All {completed} questions evaluated.
          </p>
          <p className="mt-3 text-xs text-slate-500">
            Concept matching does not measure communication,
            practical competence or hiring probability.
          </p>
        </Panel>
      )}
    </div>
  )
}
