import {
  Layers,
  Server,
  Database,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
} from 'lucide-react'

import {
  useBackendStatus,
} from './hooks/useBackendStatus'

import { normalizeApiError } from './api/errors'
import { env } from './config/env'

function App() {
  const backend = useBackendStatus()

  const status = backend.isPending
    ? 'Connecting'
    : backend.isError
      ? 'Disconnected'
      : 'Connected'

  const error = backend.isError
    ? normalizeApiError(backend.error)
    : null

  return (
    <main className="min-h-screen bg-slate-950 text-white p-6 flex items-center justify-center">
      <section className="w-full max-w-4xl">

        <div className="mb-12 text-center">

          <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-2xl border border-blue-500/30 bg-blue-500/10">
            <Layers size={40} className="text-blue-400" />
          </div>

          <p className="mb-3 text-xs font-semibold uppercase tracking-[0.3em] text-blue-400">
            Career Intelligence Platform
          </p>

          <h1 className="text-5xl font-bold">
            {env.APP_NAME}
            <span className="text-blue-400"> 2.0</span>
          </h1>

          <p className="mt-4 text-slate-400">
            Discover your potential. Engineer your career.
          </p>

        </div>

        <div className="grid gap-4 md:grid-cols-3">

          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <Layers className="mb-5 text-blue-400" />

            <p className="text-sm text-slate-400">
              Frontend
            </p>

            <h2 className="mt-2 text-xl font-semibold text-emerald-400">
              Operational
            </h2>

            <p className="mt-3 text-xs text-slate-500">
              React + TypeScript
            </p>
          </article>

          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <Server className="mb-5 text-blue-400" />

            <p className="text-sm text-slate-400">
              Backend connection
            </p>

            <h2 className={`mt-2 text-xl font-semibold ${
              backend.isError
                ? 'text-red-400'
                : backend.isPending
                  ? 'text-amber-400'
                  : 'text-emerald-400'
            }`}>
              {status}
            </h2>

            <p className="mt-3 text-xs text-slate-500">
              FastAPI
            </p>
          </article>

          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <Database className="mb-5 text-blue-400" />

            <p className="text-sm text-slate-400">
              Available API paths
            </p>

            <h2 className="mt-2 text-xl font-semibold">
              {backend.data
                ? Object.keys(backend.data.paths).length
                : '--'}
            </h2>

            <p className="mt-3 text-xs text-slate-500">
              Live API specification
            </p>
          </article>

        </div>

        <div className="mt-6 rounded-2xl border border-slate-800 bg-slate-900 p-6">

          <div className="flex items-center justify-between gap-4">

            <h2 className="font-semibold">
              Integration status
            </h2>

            <button
              type="button"
              onClick={() => void backend.refetch()}
              disabled={backend.isFetching}
              className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 disabled:opacity-50"
            >
              <RefreshCw
                size={16}
                className={
                  backend.isFetching ? 'animate-spin' : ''
                }
              />
              Refresh
            </button>

          </div>

          <div className="mt-5">

            {backend.isPending && (
              <div className="flex items-center gap-3 text-amber-400">
                <LoaderCircle className="animate-spin" size={20} />
                Connecting to SkillMirror backend...
              </div>
            )}

            {backend.isError && (
              <div className="flex items-center gap-3 text-red-400">
                <AlertCircle size={20} />
                {error?.message}
              </div>
            )}

            {backend.isSuccess && (
              <div>
                <div className="flex items-center gap-3 text-emerald-400">
                  <CheckCircle2 size={20} />
                  Frontend-backend communication successful
                </div>

                <div className="mt-5 space-y-2 text-sm text-slate-400">
                  <p>API: {backend.data.info.title}</p>
                  <p>API version: {backend.data.info.version}</p>
                  <p>OpenAPI: {backend.data.openapi}</p>
                </div>
              </div>
            )}

          </div>

        </div>

        <footer className="mt-10 text-center text-xs text-slate-600">
          SkillMirror v{env.APP_VERSION}
          {' - Integration Verification'}
        </footer>

      </section>
    </main>
  )
}

export default App
