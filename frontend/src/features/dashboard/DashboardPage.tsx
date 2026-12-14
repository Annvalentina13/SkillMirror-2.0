import {
  useQuery,
} from '@tanstack/react-query'

import {
  ArrowRight,
  Compass,
  Bookmark,
  Briefcase,
  CalendarDays,
  Brain,
  FileText,
  Route,
  Sparkles,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import { apiClient } from '../../api/client'
import { useAuth } from '../auth/useAuth'
import { useProfile } from '../auth/useProfile'

interface CareerPage {
  total: number
}

interface ApplicationStatistics {
  total: number
  by_status: Record<string, number>
  upcoming_deadlines: number
  overdue_deadlines: number
}

const quickActions = [
  {
    title: 'Career Explorer',
    description: 'Discover technology roles and their skill requirements.',
    path: '/careers',
    icon: Compass,
  },
  {
    title: 'Skill Intelligence',
    description: 'Understand your skills and identify learning gaps.',
    path: '/skills',
    icon: Brain,
  },
  {
    title: 'Resume Studio',
    description: 'Evaluate your resume and receive improvement suggestions.',
    path: '/resume',
    icon: FileText,
  },
  {
    title: 'Learning Roadmap',
    description: 'Build a structured plan for your target career.',
    path: '/roadmap',
    icon: Route,
  },
  {
    title: 'Opportunity Hub',
    description: 'Discover relevant employment opportunities.',
    path: '/opportunities',
    icon: Briefcase,
  },
  {
    title: 'AI Career Copilot',
    description: 'Get personalized guidance for your career decisions.',
    path: '/copilot',
    icon: Sparkles,
  },
]

export function DashboardPage() {
  const { user } = useAuth()
  const { profile } = useProfile()

  const careers = useQuery({
    queryKey: ['dashboard', 'careers'],
    queryFn: async () => {
      const response = await apiClient.get<CareerPage>(
        '/api/v1/careers',
        { params: { page_size: 1 } }
      )

      return response.data
    },
  })

  const bookmarks = useQuery({
    queryKey: ['dashboard', 'bookmarks', user?.id],
    queryFn: async () => {
      const response = await apiClient.get<unknown[]>(
        '/api/v1/careers/bookmarks'
      )

      return response.data
    },
  })

  const applications = useQuery({
    queryKey: ['dashboard', 'applications', user?.id],
    queryFn: async () => {
      const response =
        await apiClient.get<ApplicationStatistics>(
          '/api/v1/applications/statistics'
        )

      return response.data
    },
  })

  const firstName =
    profile.data?.full_name.trim().split(/\s+/)[0] ||
    'there'

  const stats = [
    {
      title: 'Available careers',
      value: careers.data?.total,
      loading: careers.isPending,
      error: careers.isError,
      icon: Compass,
      path: '/careers',
    },
    {
      title: 'Saved careers',
      value: bookmarks.data?.length,
      loading: bookmarks.isPending,
      error: bookmarks.isError,
      icon: Bookmark,
      path: '/careers',
    },
    {
      title: 'Applications',
      value: applications.data?.total,
      loading: applications.isPending,
      error: applications.isError,
      icon: Briefcase,
      path: '/applications',
    },
    {
      title: 'Upcoming deadlines',
      value: applications.data?.upcoming_deadlines,
      loading: applications.isPending,
      error: applications.isError,
      icon: CalendarDays,
      path: '/applications',
    },
  ]

  return (
    <section className="space-y-8">

      <div className="relative overflow-hidden rounded-3xl border border-blue-500/20 bg-gradient-to-br from-blue-950 via-slate-900 to-slate-900 p-8 lg:p-10">

        <div
          aria-hidden="true"
          className="absolute -right-20 -top-20 h-64 w-64 rounded-full bg-blue-500/10 blur-3xl"
        />

        <div className="relative">

          <p className="mb-4 text-xs font-semibold uppercase tracking-widest text-blue-400">
            Your future starts here
          </p>

          <h2 className="text-3xl font-bold tracking-tight lg:text-4xl">
            Welcome back, {firstName}.
          </h2>

          <p className="mt-4 max-w-xl leading-relaxed text-slate-400">
            Discover opportunities, understand your skills
            and build a career with confidence.
          </p>

          <Link
            to="/careers"
            className="mt-6 inline-flex items-center gap-3 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold hover:bg-blue-500"
          >
            Explore careers
            <ArrowRight size={18} />
          </Link>

        </div>

      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {stats.map((stat) => (
          <Link
            key={stat.title}
            to={stat.path}
            className="rounded-2xl border border-slate-800 bg-slate-900 p-5 transition hover:border-blue-500/40"
          >

            <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-blue-500/10">
              <stat.icon size={20} className="text-blue-400" />
            </div>

            <p className="text-sm text-slate-400">
              {stat.title}
            </p>

            <p className="mt-3 text-3xl font-bold">
              {stat.loading
                ? '...'
                : stat.error
                  ? '--'
                  : stat.value ?? '--'}
            </p>

            <p className={`mt-2 text-xs ${
              stat.error ? 'text-red-400' : 'text-slate-500'
            }`}>
              {stat.error
                ? 'Data unavailable'
                : stat.loading
                  ? 'Loading data'
                  : 'Live workspace data'}
            </p>

          </Link>
        ))}

      </div>

      <section>

        <h2 className="text-xl font-semibold">
          Your career toolkit
        </h2>

        <p className="mt-2 text-sm text-slate-400">
          Everything you need to take your next career step.
        </p>

        <div className="mt-5 grid gap-4 md:grid-cols-2 xl:grid-cols-3">

          {quickActions.map((action) => (
            <Link
              key={action.path}
              to={action.path}
              className="group rounded-2xl border border-slate-800 bg-slate-900 p-6 transition hover:border-blue-500/40 hover:bg-slate-800/70"
            >

              <div className="mb-5 flex items-center justify-between">

                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-500/10">
                  <action.icon
                    size={24}
                    className="text-blue-400"
                  />
                </div>

                <ArrowRight
                  size={18}
                  className="text-slate-600 transition group-hover:translate-x-1 group-hover:text-blue-400"
                />

              </div>

              <h3 className="font-semibold">
                {action.title}
              </h3>

              <p className="mt-3 text-sm leading-relaxed text-slate-400">
                {action.description}
              </p>

            </Link>
          ))}

        </div>

      </section>

      <footer className="border-t border-slate-800 py-5 text-xs text-slate-500">
        SkillMirror - Explainable AI-powered career intelligence
      </footer>

    </section>
  )
}
