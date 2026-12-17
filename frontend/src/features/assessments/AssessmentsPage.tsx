import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'

import {
  CheckCircle2,
  XCircle,
  ClipboardCheck,
} from 'lucide-react'

import { developmentApi } from '../development/api'
import type {
  Difficulty,
  AssessmentQuestion,
} from '../development/api'

import { AIQuestionSetup } from '../development/AIQuestionSetup'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  Score,
  SkillTags,
  TextList,
  buttonClass,
} from '../../components/ui/Common'

export function AssessmentsPage() {
  const [skills, setSkills] = useState<string[]>(['Python'])
  const [difficulty, setDifficulty] = useState<Difficulty>('all')
  const [count, setCount] = useState(5)
  const [questions, setQuestions] = useState<AssessmentQuestion[]>([])
  const [answers, setAnswers] = useState<Record<string, number>>({})

  const evaluation = useMutation({
    mutationFn: developmentApi.evaluateAssessment,
  })

  const generate = useMutation({
    mutationFn: developmentApi.generateAssessment,

    onSuccess: (data) => {
      setQuestions(data)
      setAnswers({})
      evaluation.reset()
    },
  })

  const answered = questions.filter(
    (question) => answers[question.id] !== undefined
  ).length

  const result = evaluation.data

  return (
    <div className="space-y-6">
      <PageHeader
        title="Skill Assessments"
        description="Practise custom skills with AI-generated or local questions and receive explanations for your answers."
      />

      <Panel title="Configure assessment">
        <AIQuestionSetup
          skills={skills}
          setSkills={setSkills}
          difficulty={difficulty}
          setDifficulty={setDifficulty}
          count={count}
          setCount={setCount}
          isPending={generate.isPending || evaluation.isPending}
          onGenerate={(payload) => {
            setQuestions([])
            setAnswers({})
            evaluation.reset()
            generate.mutate(payload)
          }}
          buttonLabel="Generate assessment"
        />
      </Panel>

      {generate.isPending && (
        <>
          <LoadingState />
          <p role="status" className="text-sm text-slate-400">
            Generating questions. Larger requests may require several AI batches.
          </p>
        </>
      )}
      {generate.isError && <ErrorState error={generate.error} />}

      {generate.isSuccess && generate.variables && (
        <Panel>
          <p role="status" className="text-sm text-slate-300">
            Requested: {generate.variables.count} | Generated: {questions.length}
          </p>
          {questions.length < generate.variables.count && (
            <p className="mt-2 text-sm text-amber-400">
              Fewer questions were returned than requested.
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

      {generate.isSuccess && questions.length === 0 && (
        <EmptyState message="No questions are available for this selection. Try another skill or difficulty." />
      )}

      {!!questions.length && (
        <>
          <Panel>
            <p className="text-sm text-slate-400">
              {answered} of {questions.length} questions answered
            </p>

            <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full bg-blue-500 transition-all"
                style={{
                  width: `${answered / questions.length * 100}%`,
                }}
              />
            </div>
          </Panel>

          {questions.map((question, index) => {
            const feedback = result?.feedback.find(
              (item) => item.question_id === question.id
            )

            return (
              <Panel key={question.id}>
                <p className="mb-3 text-xs font-medium text-blue-400">
                  QUESTION {index + 1} - {question.skill} - {question.difficulty}
                </p>

                <fieldset disabled={!!result || evaluation.isPending}>
                  <legend className="mb-5 text-lg font-medium">
                    {question.prompt}
                  </legend>

                  <div className="space-y-3">
                    {question.options.map((option, optionIndex) => (
                      <label
                        key={optionIndex}
                        className={`flex cursor-pointer items-center gap-3 rounded-xl border p-4 text-sm ${
                          feedback?.correct_index === optionIndex
                            ? 'border-emerald-500/50 bg-emerald-500/10'
                            : answers[question.id] === optionIndex
                              ? 'border-blue-500 bg-blue-500/10'
                              : 'border-slate-700 bg-slate-950'
                        }`}
                      >
                        <input
                          type="radio"
                          name={question.id}
                          checked={answers[question.id] === optionIndex}
                          onChange={() => setAnswers((previous) => ({
                            ...previous,
                            [question.id]: optionIndex,
                          }))}
                        />
                        {option}
                      </label>
                    ))}
                  </div>
                </fieldset>

                {feedback && (
                  <div className="mt-5 rounded-xl bg-slate-950 p-4">
                    <div className={`flex items-center gap-2 ${
                      feedback.correct
                        ? 'text-emerald-400'
                        : 'text-red-400'
                    }`}>
                      {feedback.correct
                        ? <CheckCircle2 size={18} />
                        : <XCircle size={18} />}
                      {feedback.correct ? 'Correct' : 'Incorrect'}
                    </div>

                    <p className="mt-3 text-sm leading-relaxed text-slate-300">
                      {feedback.explanation}
                    </p>
                  </div>
                )}
              </Panel>
            )
          })}

          {!result && (
            <button
              type="button"
              disabled={
                answered !== questions.length ||
                evaluation.isPending
              }
              onClick={() => evaluation.mutate(answers)}
              className={buttonClass}
            >
              <ClipboardCheck size={18} />
              {evaluation.isPending
                ? 'Evaluating...'
                : 'Submit assessment'}
            </button>
          )}
        </>
      )}

      {evaluation.isError && <ErrorState error={evaluation.error} />}

      {result && (
        <>
          <Panel title="Assessment results">
            <Score label="Assessment score" value={result.score_percent} />

            <div className="mt-6 grid grid-cols-3 gap-3 text-center">
              <div className="rounded-xl bg-slate-950 p-4">
                <p className="text-2xl font-bold">{result.total_questions}</p>
                <p className="mt-2 text-xs text-slate-400">Questions</p>
              </div>
              <div className="rounded-xl bg-slate-950 p-4">
                <p className="text-2xl font-bold text-emerald-400">
                  {result.correct_answers}
                </p>
                <p className="mt-2 text-xs text-slate-400">Correct</p>
              </div>
              <div className="rounded-xl bg-slate-950 p-4">
                <p className="text-2xl font-bold text-red-400">
                  {result.incorrect_answers}
                </p>
                <p className="mt-2 text-xs text-slate-400">Incorrect</p>
              </div>
            </div>
          </Panel>

          <Panel title="Recommended skills to practise">
            <SkillTags skills={result.recommended_skills} />
          </Panel>

          {!!result.warnings.length && (
            <Panel title="Assessment limitations">
              <TextList items={result.warnings} />
            </Panel>
          )}
        </>
      )}
    </div>
  )
}
