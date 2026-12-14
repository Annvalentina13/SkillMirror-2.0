import {
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import { LoginPage } from './features/auth/LoginPage'
import { RegisterPage } from './features/auth/RegisterPage'
import { ProfilePage } from './features/auth/ProfilePage'
import { DashboardPage } from './features/dashboard/DashboardPage'

import { CareerExplorerPage } from './features/careers/CareerExplorerPage'
import { SkillIntelligencePage } from './features/skills/SkillIntelligencePage'
import { ResumeStudioPage } from './features/resume/ResumeStudioPage'

import { RoadmapPage } from './features/roadmap/RoadmapPage'
import { CurriculumPage } from './features/curriculum/CurriculumPage'
import { AssessmentsPage } from './features/assessments/AssessmentsPage'
import { InterviewPage } from './features/interviews/InterviewPage'

import { OpportunityPage } from './features/opportunities/OpportunityPage'
import { MarketPage } from './features/market/MarketPage'
import { ApplicationsPage } from './features/applications/ApplicationsPage'

import { CopilotPage } from './features/copilot/CopilotPage'
import { PortfolioPage } from './features/portfolio/PortfolioPage'

import { ProtectedRoute } from './routes/ProtectedRoute'
import { AppLayout } from './components/layout/AppLayout'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />

      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>

          <Route path="/dashboard" element={<DashboardPage />} />

          <Route path="/careers" element={<CareerExplorerPage />} />
          <Route path="/skills" element={<SkillIntelligencePage />} />
          <Route path="/resume" element={<ResumeStudioPage />} />

          <Route path="/roadmap" element={<RoadmapPage />} />
          <Route path="/curriculum" element={<CurriculumPage />} />
          <Route path="/assessments" element={<AssessmentsPage />} />
          <Route path="/interviews" element={<InterviewPage />} />

          <Route path="/opportunities" element={<OpportunityPage />} />
          <Route path="/market" element={<MarketPage />} />
          <Route path="/applications" element={<ApplicationsPage />} />

          <Route path="/copilot" element={<CopilotPage />} />
          <Route path="/portfolio" element={<PortfolioPage />} />

        </Route>

        <Route path="/profile" element={<ProfilePage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
