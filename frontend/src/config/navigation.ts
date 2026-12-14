import {
  LayoutDashboard,
  Compass,
  Brain,
  FileText,
  Route,
  BookOpen,
  ClipboardCheck,
  MessagesSquare,
  Briefcase,
  BarChart3,
  ListChecks,
  Sparkles,
  Code,
} from 'lucide-react'

export const navigationGroups = [
  {
    title: 'Workspace',
    items: [
      {
        label: 'Dashboard',
        path: '/dashboard',
        icon: LayoutDashboard,
        description: 'Your career intelligence overview.',
      },
      {
        label: 'Career Explorer',
        path: '/careers',
        icon: Compass,
        description: 'Explore technology career pathways.',
      },
      {
        label: 'Skill Intelligence',
        path: '/skills',
        icon: Brain,
        description: 'Discover skills and identify skill gaps.',
      },
      {
        label: 'Resume Studio',
        path: '/resume',
        icon: FileText,
        description: 'Evaluate and improve your resume.',
      },
    ],
  },
  {
    title: 'Career Development',
    items: [
      {
        label: 'Learning Roadmap',
        path: '/roadmap',
        icon: Route,
        description: 'Generate structured learning plans.',
      },
      {
        label: 'Curriculum Lab',
        path: '/curriculum',
        icon: BookOpen,
        description: 'Discover curated learning curricula.',
      },
      {
        label: 'Skill Assessments',
        path: '/assessments',
        icon: ClipboardCheck,
        description: 'Evaluate your technical knowledge.',
      },
      {
        label: 'Interview Lab',
        path: '/interviews',
        icon: MessagesSquare,
        description: 'Practice technical interviews.',
      },
    ],
  },
  {
    title: 'Opportunities',
    items: [
      {
        label: 'Opportunity Hub',
        path: '/opportunities',
        icon: Briefcase,
        description: 'Discover career opportunities.',
      },
      {
        label: 'Market Intelligence',
        path: '/market',
        icon: BarChart3,
        description: 'Understand employment market demand.',
      },
      {
        label: 'Application Tracker',
        path: '/applications',
        icon: ListChecks,
        description: 'Manage your job applications.',
      },
    ],
  },
  {
    title: 'AI Intelligence',
    items: [
      {
        label: 'AI Career Copilot',
        path: '/copilot',
        icon: Sparkles,
        description: 'Receive personalized career guidance.',
      },
      {
        label: 'GitHub Portfolio',
        path: '/portfolio',
        icon: Code,
        description: 'Analyse your GitHub portfolio.',
      },
    ],
  },
]

export const navigationItems =
  navigationGroups.flatMap((group) => group.items)

