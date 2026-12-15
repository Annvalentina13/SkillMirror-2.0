import { lazy, Suspense } from 'react'
import type { ReactNode } from 'react'

import {
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import { LoginPage } from './features/auth/LoginPage'
import { RegisterPage } from './features/auth/RegisterPage'

import { ProtectedRoute } from './routes/ProtectedRoute'
import { AppLayout } from './components/layout/AppLayout'

const ProfilePage = lazy(() =>
  import('./features/auth/ProfilePage').then((module) => ({
    default: module.ProfilePage,
  }))
)

const DashboardPage = lazy(() =>
  import('./features/dashboard/DashboardPage').then((module) => ({
    default: module.DashboardPage,
  }))
)

const CareerExplorerPage = lazy(() =>
  import('./features/careers/CareerExplorerPage').then((module) => ({
    default: module.CareerExplorerPage,
  }))
)

const SkillIntelligencePage = lazy(() =>
  import('./features/skills/SkillIntelligencePage').then((module) => ({
    default: module.SkillIntelligencePage,
  }))
)

const ResumeStudioPage = lazy(() =>
  import('./features/resume/ResumeStudioPage').then((module) => ({
    default: module.ResumeStudioPage,
  }))
)

const RoadmapPage = lazy(() =>
  import('./features/roadmap/RoadmapPage').then((module) => ({
    default: module.RoadmapPage,
  }))
)

const CurriculumPage = lazy(() =>
  import('./features/curriculum/CurriculumPage').then((module) => ({
    default: module.CurriculumPage,
  }))
)

const AssessmentsPage = lazy(() =>
  import('./features/assessments/AssessmentsPage').then((module) => ({
    default: module.AssessmentsPage,
  }))
)

const InterviewPage = lazy(() =>
  import('./features/interviews/InterviewPage').then((module) => ({
    default: module.InterviewPage,
  }))
)

const OpportunityPage = lazy(() =>
  import('./features/opportunities/OpportunityPage').then((module) => ({
    default: module.OpportunityPage,
  }))
)

const MarketPage = lazy(() =>
  import('./features/market/MarketPage').then((module) => ({
    default: module.MarketPage,
  }))
)

const ApplicationsPage = lazy(() =>
  import('./features/applications/ApplicationsPage').then((module) => ({
    default: module.ApplicationsPage,
  }))
)

const CopilotPage = lazy(() =>
  import('./features/copilot/CopilotPage').then((module) => ({
    default: module.CopilotPage,
  }))
)

const PortfolioPage = lazy(() =>
  import('./features/portfolio/PortfolioPage').then((module) => ({
    default: module.PortfolioPage,
  }))
)

function PageBoundary({ children }: { children: ReactNode }) {
  return (
    <Suspense
      fallback={
        <div
          role="status"
          aria-live="polite"
          className="flex min-h-48 items-center justify-center gap-3 p-6 text-sm text-slate-400"
        >
          <span
            aria-hidden="true"
            className="h-5 w-5 animate-spin rounded-full border-2 border-slate-700 border-t-blue-400"
          />
          Loading page...
        </div>
      }
    >
      {children}
    </Suspense>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />

      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>

          <Route
            path="/dashboard"
            element={
              <PageBoundary>
                <DashboardPage />
              </PageBoundary>
            }
          />

          <Route
            path="/careers"
            element={
              <PageBoundary>
                <CareerExplorerPage />
              </PageBoundary>
            }
          />
          <Route
            path="/skills"
            element={
              <PageBoundary>
                <SkillIntelligencePage />
              </PageBoundary>
            }
          />
          <Route
            path="/resume"
            element={
              <PageBoundary>
                <ResumeStudioPage />
              </PageBoundary>
            }
          />

          <Route
            path="/roadmap"
            element={
              <PageBoundary>
                <RoadmapPage />
              </PageBoundary>
            }
          />
          <Route
            path="/curriculum"
            element={
              <PageBoundary>
                <CurriculumPage />
              </PageBoundary>
            }
          />
          <Route
            path="/assessments"
            element={
              <PageBoundary>
                <AssessmentsPage />
              </PageBoundary>
            }
          />
          <Route
            path="/interviews"
            element={
              <PageBoundary>
                <InterviewPage />
              </PageBoundary>
            }
          />

          <Route
            path="/opportunities"
            element={
              <PageBoundary>
                <OpportunityPage />
              </PageBoundary>
            }
          />
          <Route
            path="/market"
            element={
              <PageBoundary>
                <MarketPage />
              </PageBoundary>
            }
          />
          <Route
            path="/applications"
            element={
              <PageBoundary>
                <ApplicationsPage />
              </PageBoundary>
            }
          />

          <Route
            path="/copilot"
            element={
              <PageBoundary>
                <CopilotPage />
              </PageBoundary>
            }
          />
          <Route
            path="/portfolio"
            element={
              <PageBoundary>
                <PortfolioPage />
              </PageBoundary>
            }
          />

        </Route>

        <Route
          path="/profile"
          element={
            <PageBoundary>
              <ProfilePage />
            </PageBoundary>
          }
        />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
