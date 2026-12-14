import {
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import { LoginPage } from './features/auth/LoginPage'
import { RegisterPage } from './features/auth/RegisterPage'
import { ProfilePage } from './features/auth/ProfilePage'
import { DashboardPage } from './features/dashboard/DashboardPage'
import { ProtectedRoute } from './routes/ProtectedRoute'
import { AppLayout } from './components/layout/AppLayout'
import { ModulePage } from './pages/ModulePage'
import { navigationItems } from './config/navigation'

function App() {
  return (
    <Routes>

      <Route
        path="/"
        element={<Navigate to="/dashboard" replace />}
      />

      <Route path="/login" element={<LoginPage />} />

      <Route path="/register" element={<RegisterPage />} />

      <Route element={<ProtectedRoute />}>

        <Route element={<AppLayout />}>

          <Route
            path="/dashboard"
            element={<DashboardPage />}
          />

          {navigationItems
            .filter((item) => item.path !== '/dashboard')
            .map((item) => (
              <Route
                key={item.path}
                path={item.path}
                element={<ModulePage path={item.path} />}
              />
            ))}

        </Route>

        <Route
          path="/profile"
          element={<ProfilePage />}
        />

      </Route>

      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />

    </Routes>
  )
}

export default App
