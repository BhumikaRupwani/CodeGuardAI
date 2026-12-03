import Reports from './pages/reports/Reports'
import Analytics from './pages/analytics/Analytics'
import Dependencies from './pages/dependencies/Dependencies'
import Assistant from './pages/assistant/Assistant'
import CodeReview from './pages/code-review/CodeReview'
import Repositories from './pages/repositories/Repositories'
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'
import DashboardLayout from './layouts/DashboardLayout'
import Overview from './pages/overview/Overview'
import ModulePage from './components/common/ModulePage'

const modules = [
  {
    path: 'repositories',
    title: 'Repositories',
    description: 'Connect and manage your GitHub repositories.',
  },
  {
    path: 'explorer',
    title: 'Code Explorer',
    description: 'Explore repository files and source code.',
  },
  {
    path: 'code-review',
    title: 'AI Code Review',
    description: 'Discover intelligent code improvement recommendations.',
  },
  {
    path: 'security',
    title: 'Security Centre',
    description: 'Identify and monitor potential security vulnerabilities.',
  },
  {
    path: 'dependencies',
    title: 'Dependencies',
    description: 'Monitor software packages and dependency risks.',
  },
  {
    path: 'tests',
    title: 'Test Lab',
    description: 'Generate and manage automated software tests.',
  },
  {
    path: 'assistant',
    title: 'AI Assistant',
    description: 'Interact with your repository using natural language.',
  },
  {
    path: 'analytics',
    title: 'Analytics',
    description: 'Understand software quality and development trends.',
  },
  {
    path: 'reports',
    title: 'Reports',
    description: 'Generate and download code analysis reports.',
  },
  {
    path: 'settings',
    title: 'Settings',
    description: 'Manage your workspace configuration.',
  },
]

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route index element={<Overview />} />

          <Route path="repositories" element={<Repositories />} />
          <Route path="code-review" element={<CodeReview />} />
          <Route path="assistant" element={<Assistant />} />
          <Route path="dependencies" element={<Dependencies />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="reports" element={<Reports />} />

          {modules.filter(module => !['repositories', 'code-review', 'assistant', 'dependencies', 'analytics', 'reports'].includes(module.path)).map(module => (
            <Route
              key={module.path}
              path={module.path}
              element={
                <ModulePage
                  title={module.title}
                  description={module.description}
                />
              }
            />
          ))}

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
