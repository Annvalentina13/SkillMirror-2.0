import { useState } from 'react'
import { Plus, X, Sparkles } from 'lucide-react'
import type { Difficulty } from './api'
import { inputClass, buttonClass, secondaryButtonClass } from '../../components/ui/Common'

type Props = {
  skills: string[]
  setSkills: (skills: string[]) => void
  difficulty: Difficulty
  setDifficulty: (difficulty: Difficulty) => void
  count: number
  setCount: (count: number) => void
  isPending: boolean
  onGenerate: (payload: { skills: string[]; difficulty: Difficulty; count: number }) => void
  buttonLabel: string
}

const difficulties: { value: Difficulty; label: string }[] = [
  { value: 'all', label: 'Mixed difficulty' },
  { value: 'beginner', label: 'Beginner' },
  { value: 'intermediate', label: 'Intermediate' },
  { value: 'advanced', label: 'Advanced' },
]

export function AIQuestionSetup({ skills, setSkills, difficulty, setDifficulty, count, setCount, isPending, onGenerate, buttonLabel }: Props) {
  const [draft, setDraft] = useState('')
  const [error, setError] = useState('')

  function mergedSkills(): string[] | null {
    const next = [...skills]
    const seen = new Set(next.map((skill) => skill.toLowerCase()))
    for (const raw of draft.split(',')) {
      const skill = raw.trim().replace(/\s+/g, ' ')
      if (!skill) continue
      if (skill.length > 150) {
        setError('Each skill must be at most 150 characters.')
        return null
      }
      const key = skill.toLowerCase()
      if (!seen.has(key)) {
        next.push(skill)
        seen.add(key)
      }
    }
    if (next.length > 30) {
      setError('Select at most 30 skills.')
      return null
    }
    return next
  }

  function addSkills() {
    const next = mergedSkills()
    if (!next) return
    setSkills(next)
    setDraft('')
    setError('')
  }

  function generate() {
    const next = mergedSkills()
    if (!next) return
    if (!next.length) {
      setError('Enter at least one skill.')
      return
    }
    if (!Number.isInteger(count) || count < 1 || count > 25) {
      setError('Choose between 1 and 25 questions.')
      return
    }
    setSkills(next)
    setDraft('')
    setError('')
    onGenerate({ skills: next, difficulty, count })
  }

  return (
    <div className="space-y-5">
      <div className="space-y-3">
        <label className="block text-sm font-medium" htmlFor="lab-skill-input">Custom skills</label>
        <div className="flex flex-wrap gap-2">
          {skills.map((skill) => (
            <button key={skill} type="button" disabled={isPending} aria-label={`Remove ${skill}`}
              onClick={() => { setSkills(skills.filter((item) => item !== skill)); setError('') }}
              className="inline-flex items-center gap-2 rounded-full border border-blue-500/40 bg-blue-500/10 px-3 py-1 text-sm text-blue-300 disabled:opacity-50">
              {skill}<X size={14} />
            </button>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <input id="lab-skill-input" value={draft} disabled={isPending} maxLength={4500}
            onChange={(event) => { setDraft(event.target.value); setError('') }}
            onKeyDown={(event) => { if (event.key === 'Enter') { event.preventDefault(); addSkills() } }}
            placeholder="e.g. Kubernetes, Docker, Excel" className={`${inputClass} flex-1 min-w-0`} />
          <button type="button" disabled={isPending || !draft.trim()} onClick={addSkills} className={secondaryButtonClass}><Plus size={16} /> Add</button>
        </div>
        <p className="text-xs text-slate-400">Enter custom skills, separated by commas. AI generation is used when configured; local questions may be used as fallback. Multiple skills do not guarantee equal coverage.</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="space-y-2 text-sm"><span>Difficulty</span>
          <select disabled={isPending} value={difficulty} onChange={(event) => setDifficulty(event.target.value as Difficulty)} className={inputClass}>
            {difficulties.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
          </select>
        </label>
        <label className="space-y-2 text-sm"><span>Question count</span>
          <select disabled={isPending} value={count} onChange={(event) => setCount(Number(event.target.value))} className={inputClass}>
            {Array.from({ length: 25 }, (_, index) => index + 1).map((value) => <option key={value} value={value}>{value}</option>)}
          </select>
        </label>
      </div>
      {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
      <button type="button" disabled={isPending} onClick={generate} className={buttonClass}>
        <Sparkles size={18} /> {isPending ? 'Please wait…' : buttonLabel}
      </button>
    </div>
  )
}
