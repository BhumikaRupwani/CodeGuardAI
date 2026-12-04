import { lazy, Suspense } from 'react'


import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'
import DashboardLayout from './layouts/DashboardLayout'
import Overview from './pages/overview/Overview'
import ModulePage from './components/common/ModulePage'

const Reports = lazy(() => import('./pages/reports/Reports'))
const Analytics = lazy(() => import('./pages/analytics/Analytics'))
const Dependencies = lazy(() => import('./pages/dependencies/Dependencies'))
const Assistant = lazy(() => import('./pages/assistant/Assistant'))
const CodeReview = lazy(() => import('./pages/code-review/CodeReview'))
const Repositories = lazy(() => import('./pages/repositories/Repositories'))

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


function PageLoader() {
  return (
    <div
      role="status"
      className="flex min-h-[400px] flex-col items-center justify-center gap-4"
    >
      <div className="h-10 w-10 animate-spin rounded-full border-4 border-slate-700 border-t-cyan-400" />
      <p className="text-sm text-slate-400">
        Loading workspace module...
      </p>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route index element={<Overview />} />

          <Route path="repositories" element={<Suspense fallback={<PageLoader />}><Repositories /></Suspense>} />
          <Route path="code-review" element={<Suspense fallback={<PageLoader />}><CodeReview /></Suspense>} />
          <Route path="assistant" element={<Suspense fallback={<PageLoader />}><Assistant /></Suspense>} />
          <Route path="dependencies" element={<Suspense fallback={<PageLoader />}><Dependencies /></Suspense>} />
          <Route path="analytics" element={<Suspense fallback={<PageLoader />}><Analytics /></Suspense>} />
          <Route path="reports" element={<Suspense fallback={<PageLoader />}><Reports /></Suspense>} />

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
