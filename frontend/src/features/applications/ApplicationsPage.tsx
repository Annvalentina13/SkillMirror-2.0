import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import { Plus, Pencil, Trash2, Save, X } from 'lucide-react'
import { toast } from 'sonner'

import {
  employmentApi,
  applicationStatuses,
} from '../employment/api'

import type {
  ApplicationInput,
  ApplicationRecord,
  ApplicationStatus,
} from '../employment/api'

import { normalizeApiError } from '../../api/errors'

import {
  PageHeader,
  Panel,
  LoadingState,
  ErrorState,
  EmptyState,
  inputClass,
  buttonClass,
  secondaryButtonClass,
} from '../../components/ui/Common'

const blank: ApplicationInput = {
  company: '',
  job_title: '',
  location: '',
  job_url: '',
  status: 'saved',
  applied_on: '',
  deadline: '',
  notes: '',
}

export function ApplicationsPage() {
  const queryClient = useQueryClient()

  const [filter, setFilter] =
    useState<ApplicationStatus | ''>('')

  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<string | null>(null)
  const [form, setForm] = useState<ApplicationInput>({ ...blank })

  const applications = useQuery({
    queryKey: ['applications', 'list', filter],
    queryFn: () => employmentApi.applications(filter || undefined),
  })

  const statistics = useQuery({
    queryKey: ['applications', 'statistics'],
    queryFn: employmentApi.statistics,
  })

  async function refresh() {
    await Promise.all([
      queryClient.invalidateQueries({
        queryKey: ['applications'],
      }),
      queryClient.invalidateQueries({
        queryKey: ['dashboard', 'applications'],
      }),
    ])
  }

  function closeForm() {
    setFormOpen(false)
    setEditing(null)
    setForm({ ...blank })
  }

  const save = useMutation({
    mutationFn: ({
      id,
      payload,
    }: {
      id: string | null
      payload: ApplicationInput
    }) => id
      ? employmentApi.updateApplication(id, payload)
      : employmentApi.createApplication(payload),

    onSuccess: async () => {
      closeForm()
      await refresh()
      toast.success('Application saved.')
    },

    onError: (error) =>
      toast.error(normalizeApiError(error).message),
  })

  const changeStatus = useMutation({
    mutationFn: ({
      id,
      status,
    }: {
      id: string
      status: ApplicationStatus
    }) => employmentApi.updateApplication(id, { status }),

    onSuccess: async () => {
      await refresh()
      toast.success('Status updated.')
    },

    onError: (error) =>
      toast.error(normalizeApiError(error).message),
  })

  const remove = useMutation({
    mutationFn: employmentApi.deleteApplication,

    onSuccess: async () => {
      await refresh()
      toast.success('Application deleted.')
    },

    onError: (error) =>
      toast.error(normalizeApiError(error).message),
  })

  function openEdit(item: ApplicationRecord) {
    setEditing(item.id)

    setForm({
      company: item.company,
      job_title: item.job_title,
      location: item.location ?? '',
      job_url: item.job_url ?? '',
      status: item.status ?? 'saved',
      applied_on: item.applied_on ?? '',
      deadline: item.deadline ?? '',
      notes: item.notes ?? '',
    })

    setFormOpen(true)
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (
      save.isPending ||
      !form.company.trim() ||
      !form.job_title.trim()
    ) return

    if (form.job_url?.trim()) {
      try {
        const url = new URL(form.job_url.trim())
        if (!['http:', 'https:'].includes(url.protocol)) {
          throw new Error('Invalid protocol')
        }
      } catch {
        toast.error('Enter a valid HTTP or HTTPS job URL.')
        return
      }
    }

    save.mutate({
      id: editing,
      payload: {
        ...form,
        company: form.company.trim(),
        job_title: form.job_title.trim(),
        location: form.location?.trim() || null,
        job_url: form.job_url?.trim() || null,
        notes: form.notes?.trim() || null,
        applied_on: form.applied_on || null,
        deadline: form.deadline || null,
      },
    })
  }

  const stats = statistics.data

  const fields = [
    { key: 'company', label: 'Company', max: 200, required: true },
    { key: 'job_title', label: 'Job title', max: 200, required: true },
    { key: 'location', label: 'Location', max: 200, required: false },
    { key: 'job_url', label: 'Job URL', max: 2083, required: false },
  ] as const

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <PageHeader
          title="Application Tracker"
          description="Organize your applications, monitor deadlines and track your career progress."
        />

        <button
          onClick={() => {
            setEditing(null)
            setForm({ ...blank })
            setFormOpen(true)
          }}
          disabled={save.isPending}
          className={buttonClass}
        >
          <Plus size={18} />
          Add application
        </button>
      </div>

      {statistics.isError && <ErrorState error={statistics.error} />}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ['Total applications', stats?.total],
          ['Interviews', stats?.by_status.interview ?? (stats ? 0 : undefined)],
          ['Upcoming deadlines', stats?.upcoming_deadlines],
          ['Overdue deadlines', stats?.overdue_deadlines],
        ].map(([label, value]) => (
          <Panel key={label}>
            <p className="text-sm text-slate-400">{label}</p>
            <p className="mt-3 text-3xl font-bold">
              {statistics.isPending ? '...' : value ?? '--'}
            </p>
          </Panel>
        ))}
      </div>

      {formOpen && (
        <Panel title={editing ? 'Edit application' : 'New application'}>
          <form onSubmit={submit} className="space-y-5">
            <fieldset disabled={save.isPending} className="space-y-5">

              <div className="grid gap-4 md:grid-cols-2">
                {fields.map((field) => (
                  <label key={field.key} className="block space-y-2">
                    <span className="text-sm">{field.label}</span>

                    <input
                      value={form[field.key] ?? ''}
                      required={field.required}
                      maxLength={field.max}
                      type={field.key === 'job_url' ? 'url' : 'text'}
                      onChange={(e) => setForm((previous) => ({
                        ...previous,
                        [field.key]: e.target.value,
                      }))}
                      className={inputClass}
                    />
                  </label>
                ))}

                <label className="block space-y-2">
                  <span className="text-sm">Application status</span>

                  <select
                    value={form.status ?? 'saved'}
                    onChange={(e) => setForm((previous) => ({
                      ...previous,
                      status: e.target.value as ApplicationStatus,
                    }))}
                    className={inputClass}
                  >
                    {applicationStatuses.map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>
                </label>

                {(['applied_on', 'deadline'] as const).map((key) => (
                  <label key={key} className="block space-y-2">
                    <span className="text-sm capitalize">
                      {key.replace('_', ' ')}
                    </span>

                    <input
                      type="date"
                      value={form[key] ?? ''}
                      onChange={(e) => setForm((previous) => ({
                        ...previous,
                        [key]: e.target.value,
                      }))}
                      className={inputClass}
                    />
                  </label>
                ))}
              </div>

              <label className="block space-y-2">
                <span className="text-sm">Notes</span>

                <textarea
                  rows={5}
                  maxLength={10000}
                  value={form.notes ?? ''}
                  onChange={(e) => setForm((previous) => ({
                    ...previous,
                    notes: e.target.value,
                  }))}
                  className={inputClass}
                />
              </label>

              <div className="flex gap-3">
                <button
                  type="submit"
                  disabled={save.isPending}
                  className={buttonClass}
                >
                  <Save size={16} />
                  {save.isPending ? 'Saving...' : 'Save application'}
                </button>

                <button
                  type="button"
                  onClick={closeForm}
                  className={secondaryButtonClass}
                >
                  <X size={16} />
                  Cancel
                </button>
              </div>

            </fieldset>
          </form>
        </Panel>
      )}

      <Panel title="Your applications">
        <select
          aria-label="Filter application status"
          value={filter}
          onChange={(e) =>
            setFilter(e.target.value as ApplicationStatus | '')
          }
          className={`mb-6 ${inputClass}`}
        >
          <option value="">All statuses</option>
          {applicationStatuses.map((status) => (
            <option key={status} value={status}>
              {status}
            </option>
          ))}
        </select>

        {applications.isPending && <LoadingState />}
        {applications.isError && <ErrorState error={applications.error} />}

        {applications.isSuccess && !applications.data.length && (
          <EmptyState message="No applications match this view." />
        )}

        <div className="space-y-4">
          {applications.data?.map((item) => (
            <article
              key={item.id}
              className="rounded-xl border border-slate-800 bg-slate-950 p-5"
            >
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <h3 className="text-lg font-semibold">
                    {item.job_title}
                  </h3>

                  <p className="mt-2 text-sm text-slate-400">
                    {item.company} | {item.location || 'Location not specified'}
                  </p>
                </div>

                <select
                  aria-label={`Status of ${item.job_title}`}
                  value={item.status ?? 'saved'}
                  disabled={changeStatus.isPending || remove.isPending}
                  onChange={(e) => changeStatus.mutate({
                    id: item.id,
                    status: e.target.value as ApplicationStatus,
                  })}
                  className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm"
                >
                  {applicationStatuses.map((status) => (
                    <option key={status} value={status}>
                      {status}
                    </option>
                  ))}
                </select>
              </div>

              <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-500">
                <span>Applied: {item.applied_on ?? 'Not specified'}</span>
                <span>Deadline: {item.deadline ?? 'Not specified'}</span>
              </div>

              {item.notes && (
                <p className="mt-4 whitespace-pre-wrap text-sm text-slate-300">
                  {item.notes}
                </p>
              )}

              <div className="mt-5 flex flex-wrap gap-3 border-t border-slate-800 pt-4">
                <button
                  disabled={save.isPending || remove.isPending}
                  onClick={() => openEdit(item)}
                  className={secondaryButtonClass}
                >
                  <Pencil size={16} />
                  Edit
                </button>

                <button
                  disabled={remove.isPending}
                  onClick={() => {
                    if (window.confirm('Delete this application record?')) {
                      remove.mutate(item.id)
                    }
                  }}
                  className="inline-flex items-center gap-2 rounded-lg border border-red-500/30 px-4 py-2 text-sm text-red-400"
                >
                  <Trash2 size={16} />
                  Delete
                </button>
              </div>
            </article>
          ))}
        </div>
      </Panel>
    </div>
  )
}
