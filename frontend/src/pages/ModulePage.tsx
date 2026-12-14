import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'

import { navigationItems } from '../config/navigation'

interface ModulePageProps {
  path: string
}

export function ModulePage({ path }: ModulePageProps) {
  const module = navigationItems.find(
    (item) => item.path === path
  )

  if (!module) return null

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-8">

      <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-xl bg-blue-500/10">
        <module.icon size={28} className="text-blue-400" />
      </div>

      <h2 className="text-2xl font-bold">
        {module.label}
      </h2>

      <p className="mt-3 text-slate-400">
        {module.description}
      </p>

      <div className="mt-6 rounded-xl border border-slate-700 bg-slate-950 p-5">

        <p className="text-sm font-medium text-blue-400">
          Frontend integration pending
        </p>

        <p className="mt-2 text-sm text-slate-400">
          This module will become available after its
          frontend implementation is completed.
        </p>

      </div>

      <Link
        to="/dashboard"
        className="mt-6 inline-flex items-center gap-2 text-sm text-blue-400"
      >
        <ArrowLeft size={16} />
        Back to dashboard
      </Link>

    </section>
  )
}
