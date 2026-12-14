import type { ReactNode } from 'react'
import { LoaderCircle, AlertCircle } from 'lucide-react'
import { normalizeApiError } from '../../api/errors'

export const inputClass =
  'w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none focus:border-blue-500 disabled:opacity-50'

export const buttonClass =
  'inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-blue-500 disabled:opacity-50'

export const secondaryButtonClass =
  'inline-flex items-center justify-center gap-2 rounded-xl border border-slate-700 px-4 py-2.5 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50'

export function PageHeader({
  title,
  description,
}: {
  title: string
  description: string
}) {
  return (
    <div className="mb-8">
      <h2 className="text-3xl font-bold tracking-tight">
        {title}
      </h2>
      <p className="mt-3 text-sm leading-relaxed text-slate-400">
        {description}
      </p>
    </div>
  )
}

export function Panel({
  children,
  title,
}: {
  children: ReactNode
  title?: string
}) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
      {title && (
        <h3 className="mb-5 text-lg font-semibold">
          {title}
        </h3>
      )}
      {children}
    </section>
  )
}

export function LoadingState() {
  return (
    <div role="status" className="flex items-center justify-center gap-3 py-12 text-slate-400">
      <LoaderCircle size={22} className="animate-spin" />
      Loading...
    </div>
  )
}

export function ErrorState({
  error,
}: {
  error: unknown
}) {
  return (
    <div role="alert" className="flex items-center gap-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400">
      <AlertCircle size={20} className="shrink-0" />
      {normalizeApiError(error).message}
    </div>
  )
}

export function EmptyState({
  message,
}: {
  message: string
}) {
  return (
    <div className="rounded-xl border border-dashed border-slate-700 p-8 text-center text-sm text-slate-400">
      {message}
    </div>
  )
}

export function SkillTags({
  skills,
  tone = 'blue',
}: {
  skills: string[]
  tone?: 'blue' | 'green' | 'red'
}) {
  const colors = {
    blue: 'bg-blue-500/10 text-blue-300',
    green: 'bg-emerald-500/10 text-emerald-300',
    red: 'bg-red-500/10 text-red-300',
  }

  if (!skills.length) {
    return <p className="text-sm text-slate-500">None</p>
  }

  return (
    <div className="flex flex-wrap gap-2">
      {skills.map((skill, index) => (
        <span
          key={`${skill}-${index}`}
          className={`rounded-lg px-3 py-1.5 text-xs font-medium ${colors[tone]}`}
        >
          {skill}
        </span>
      ))}
    </div>
  )
}

export function Score({
  label,
  value,
}: {
  label: string
  value: number
}) {
  const safeValue = Math.max(0, Math.min(100, value))

  return (
    <div>
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-4xl font-bold">
        {safeValue.toFixed(1)}%
      </p>
      <div
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={safeValue}
        className="mt-4 h-3 overflow-hidden rounded-full bg-slate-800"
      >
        <div
          className="h-full rounded-full bg-blue-500 transition-all"
          style={{ width: `${safeValue}%` }}
        />
      </div>
    </div>
  )
}

export function TextList({
  items,
}: {
  items: string[]
}) {
  if (!items.length) {
    return <p className="text-sm text-slate-500">None</p>
  }

  return (
    <ul className="space-y-3">
      {items.map((item, index) => (
        <li
          key={index}
          className="flex gap-3 text-sm leading-relaxed text-slate-300"
        >
          <span className="text-blue-400">•</span>
          <span>{item}</span>
        </li>
      ))}
    </ul>
  )
}
