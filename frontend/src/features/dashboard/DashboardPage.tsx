import { Link } from 'react-router-dom'
import {
  Layers,
  LogOut,
  ShieldCheck,
  User,
  LayoutDashboard,
} from 'lucide-react'

import { useAuth } from '../auth/useAuth'

export function DashboardPage() {
  const { user, logout } = useAuth()

  return (
    <main className="min-h-screen bg-slate-950 text-white">

      <header className="flex items-center justify-between border-b border-slate-800 bg-slate-900 px-8 py-5">

        <div className="flex items-center gap-3">
          <Layers className="text-blue-400" size={28} />

          <h1 className="text-xl font-bold">
            SkillMirror
            
          </h1>
        </div>

                <Link
          to="/profile"
          className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800"
        >
          <User size={16} />
          My profile
        </Link>

        <button
          type="button"
          onClick={logout}
          className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800"
        >
          <LogOut size={16} />
          Sign out
        </button>

      </header>

      <section className="mx-auto max-w-6xl p-8">

        <div className="mb-8">
          <p className="mb-2 text-sm text-blue-400">
            YOUR CAREER WORKSPACE
          </p>

          <h2 className="text-3xl font-bold">
            Welcome to SkillMirror
          </h2>

          <p className="mt-3 text-slate-400">
            Your career intelligence journey starts here.
          </p>
        </div>

        <div className="grid gap-5 md:grid-cols-3">

          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <User className="mb-4 text-blue-400" />

            <p className="text-sm text-slate-400">
              Signed-in account
            </p>

            <p className="mt-2 break-all font-medium">
              {user?.email}
            </p>
          </article>

          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <ShieldCheck className="mb-4 text-emerald-400" />

            <p className="text-sm text-slate-400">
              Authentication status
            </p>

            <p className="mt-2 font-medium text-emerald-400">
              Authenticated
            </p>
          </article>

          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <LayoutDashboard className="mb-4 text-blue-400" />

            <p className="text-sm text-slate-400">
              Workspace
            </p>

            <p className="mt-2 font-medium">
              Active
            </p>
          </article>

        </div>

        <div className="mt-8 rounded-2xl border border-slate-800 bg-slate-900 p-8">

          <div className="flex items-center gap-3">
            <ShieldCheck className="text-emerald-400" />

            <h3 className="text-xl font-semibold">
              Authentication successful
            </h3>
          </div>

          <p className="mt-4 text-slate-400">
            You have successfully accessed a protected SkillMirror page.
          </p>

          <p className="mt-3 text-sm text-slate-500">
            Career intelligence modules will be integrated into
            this workspace during the next development stage.
          </p>

        </div>

      </section>

    </main>
  )
}


