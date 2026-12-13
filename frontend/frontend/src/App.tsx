
import {
  CheckCircle2,
  Layers3,
  ShieldCheck,
  Code2,
  Database,
} from 'lucide-react'

const technologies = [
  'React',
  'TypeScript',
  'Vite',
  'Tailwind CSS',
]

function App() {
  return (
    <main className="min-h-screen bg-slate-950 text-white flex items-center justify-center p-6">
      <section className="w-full max-w-2xl text-center">

        <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-2xl border border-blue-500/30 bg-blue-500/10">
          <Layers3 size={40} className="text-blue-400" />
        </div>

        <p className="mb-4 text-xs font-semibold uppercase tracking-[0.3em] text-blue-400">
          Career Intelligence Platform
        </p>

        <h1 className="text-4xl font-bold tracking-tight sm:text-6xl">
          SkillMirror
          <span className="text-blue-400"> 2.0</span>
        </h1>

        <p className="mx-auto mt-5 max-w-lg text-lg leading-relaxed text-slate-400">
          Discover your potential. Understand your skills.
          Engineer your career.
        </p>

        <div className="mt-10 grid gap-4 sm:grid-cols-3">

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <Code2 className="mx-auto mb-3 text-blue-400" />
            <p className="text-sm font-medium">
              Frontend
            </p>
            <p className="mt-2 text-xs text-emerald-400">
              Initialized
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <Database className="mx-auto mb-3 text-blue-400" />
            <p className="text-sm font-medium">
              Backend
            </p>
            <p className="mt-2 text-xs text-emerald-400">
              190 tests passed
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <ShieldCheck className="mx-auto mb-3 text-blue-400" />
            <p className="text-sm font-medium">
              Dependencies
            </p>
            <p className="mt-2 text-xs text-emerald-400">
              0 reported vulnerabilities
            </p>
          </div>

        </div>

        <div className="mt-8 flex flex-wrap justify-center gap-2">
          {technologies.map((technology) => (
            <span
              key={technology}
              className="rounded-full border border-slate-800 px-4 py-2 text-xs text-slate-400"
            >
              {technology}
            </span>
          ))}
        </div>

        <div className="mt-10 flex items-center justify-center gap-2 text-sm text-emerald-400">
          <CheckCircle2 size={18} />
          Frontend initialization successful
        </div>

        <footer className="mt-12 text-xs text-slate-600">
          SkillMirror 2.0 · Development Build
        </footer>

      </section>
    </main>
  )
}

export default App
