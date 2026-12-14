import type { Difficulty, QuestionRequest } from './api'
import { parseSkills } from '../skills/api'
import { inputClass, buttonClass } from '../../components/ui/Common'

interface QuestionSetupProps {
  skills: string
  setSkills: (value: string) => void
  difficulty: Difficulty
  setDifficulty: (value: Difficulty) => void
  count: number
  setCount: (value: number) => void
  isPending: boolean
  onGenerate: (payload: QuestionRequest) => void
  buttonLabel: string
}

export function QuestionSetup({
  skills,
  setSkills,
  difficulty,
  setDifficulty,
  count,
  setCount,
  isPending,
  onGenerate,
  buttonLabel,
}: QuestionSetupProps) {
  const parsed = parseSkills(skills)

  return (
    <fieldset disabled={isPending} className="space-y-5">
      <label className="block space-y-2">
        <span className="text-sm font-medium">Skills to practise</span>
        <textarea
          rows={3}
          value={skills}
          onChange={(e) => setSkills(e.target.value)}
          placeholder="Python, SQL, Git..."
          className={inputClass}
        />
      </label>

      <div className="grid gap-4 md:grid-cols-2">
        <label className="block space-y-2">
          <span className="text-sm font-medium">Difficulty</span>
          <select
            value={difficulty}
            onChange={(e) =>
              setDifficulty(e.target.value as Difficulty)
            }
            className={inputClass}
          >
            <option value="all">All levels</option>
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </label>

        <label className="block space-y-2">
          <span className="text-sm font-medium">Number of questions</span>
          <input
            type="number"
            min={1}
            max={25}
            step={1}
            value={count}
            onChange={(e) => setCount(Number(e.target.value))}
            className={inputClass}
          />
        </label>
      </div>

      <button
        type="button"
        disabled={
          isPending ||
          !parsed.length ||
          parsed.length > 30 ||
          !Number.isInteger(count) ||
          count < 1 ||
          count > 25
        }
        onClick={() => onGenerate({
          skills: parsed,
          difficulty,
          count,
        })}
        className={buttonClass}
      >
        {isPending ? 'Processing...' : buttonLabel}
      </button>
    </fieldset>
  )
}
