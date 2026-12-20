import { getScanHistory } from '../../services/scanHistory'
import { getRepositories } from '../../services/repositories'
import { getAnalyticsHistory } from '../../services/analyticsHistory'
import {
  GitBranch,
  ShieldAlert,
  Bug,
  Activity,
  ArrowUpRight,
  Clock,
  Server,
  Code2,
  ScanLine,
  Bot,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import StatCard from '../../components/dashboard/StatCard'
import QualityTrend from '../../components/charts/QualityTrend'
import { useSystemHealth } from '../../hooks/useSystemHealth'

const actions = [
  {
    title: 'Connect Repository',
    description: 'Manage GitHub projects',
    path: '/repositories',
    icon: GitBranch,
  },
  {
    title: 'Review Code',
    description: 'AI-powered code analysis',
    path: '/code-review',
    icon: ScanLine,
  },
  {
    title: 'Dependency Security',
    description: 'Inspect package vulnerabilities',
    path: '/dependencies',
    icon: ShieldAlert,
  },
  {
    title: 'AI Assistant',
    description: 'Understand your codebase',
    path: '/assistant',
    icon: Bot,
  },
]

export default function Overview() {
  const { health, loading, latency } = useSystemHealth()

  const connected = health?.status === 'healthy'
  const scans = getScanHistory()
  const repositories = getRepositories()
  const history = getAnalyticsHistory()
  const latest = scans[0]?.report
  const findings = latest?.files.reduce(
    (total, file) => total + file.issues.filter(
      issue => issue.type === 'Security'
    ).length, 0
  )
  const bugs = latest?.files.reduce(
    (total, file) => total + file.issues.filter(
      issue => issue.type === 'Bug'
    ).length, 0
  )

  return (
    <div className="mx-auto max-w-[1600px] space-y-7">

      <section className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-cyan-400">
            DEVELOPER WORKSPACE
          </p>

          <h1 className="mt-2 text-3xl font-bold text-white">
            Workspace Overview
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Monitor software quality, security and development activity.
          </p>
        </div>

        <Link
          to="/repositories"
          className="flex items-center gap-2 rounded-lg bg-cyan-600 px-5 py-3 text-sm font-semibold text-white hover:bg-cyan-500"
        >
          <GitBranch size={18} />
          Connect Repository
        </Link>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        <StatCard
          title="Repositories"
          value={String(repositories.length)}
          description="Saved GitHub repositories"
          icon={GitBranch}
          color="text-cyan-400"
        />

        <StatCard
          title="Security Findings"
          value={findings === undefined ? "—" : String(findings)}
          description="Latest repository scan"
          icon={ShieldAlert}
          color="text-red-400"
        />

        <StatCard
          title="Detected Bugs"
          value={bugs === undefined ? "—" : String(bugs)}
          description="Latest repository scan"
          icon={Bug}
          color="text-amber-400"
        />

        <StatCard
          title="Security Score"
          value={latest?.security.score == null ? "—" : `${latest.security.score}/100`}
          description="Latest scan · analyzed files only"
          icon={Activity}
          color="text-green-400"
        />

      </section>

      <section className="grid gap-5 xl:grid-cols-3">

        <div className="xl:col-span-2">
          <QualityTrend />
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

          <div className="flex items-center gap-3">
            <Server size={22} className="text-cyan-400" />

            <h2 className="text-lg font-semibold text-white">
              System Status
            </h2>
          </div>

          <div className="mt-6 space-y-5">

            <div className="flex justify-between text-sm">
              <span className="text-slate-400">
                Backend API
              </span>

              <span className={
                connected ? 'text-green-400' : 'text-amber-400'
              }>
                {loading ? 'Checking...' : connected ? 'Operational' : 'Offline'}
              </span>
            </div>

            <div className="flex justify-between text-sm">
              <span className="text-slate-400">
                Frontend
              </span>

              <span className="text-green-400">
                Operational
              </span>
            </div>

            <div className="flex justify-between text-sm">
              <span className="text-slate-400">
                API Version
              </span>

              <span>{health?.version ?? '—'}</span>
            </div>

            <div className="flex justify-between text-sm">
              <span className="text-slate-400">
                Response Time
              </span>

              <span>
                {latency !== null ? `${latency} ms` : '—'}
              </span>
            </div>

            

            <div className="flex justify-between text-sm">
              <span className="text-slate-400">
                Storage
              </span>

              <span className="text-slate-300">Browser local</span>
            </div>

          </div>

          <div className="mt-6 border-t border-slate-800 pt-4 text-xs text-slate-500">
            Automatically checks backend every 30 seconds
          </div>

        </div>

      </section>

      <section>
        <h2 className="mb-4 text-lg font-semibold text-white">
          Quick Actions
        </h2>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

          {actions.map(({ title, description, path, icon: Icon }) => (
            <Link
              key={path}
              to={path}
              className="group rounded-xl border border-slate-800 bg-[#0d1320] p-5 hover:border-cyan-700"
            >
              <div className="flex justify-between">
                <Icon size={24} className="text-cyan-400" />
                <ArrowUpRight size={17} className="text-slate-500 group-hover:text-cyan-400" />
              </div>

              <h3 className="mt-4 font-semibold text-white">
                {title}
              </h3>

              <p className="mt-1 text-xs text-slate-400">
                {description}
              </p>
            </Link>
          ))}

        </div>
      </section>

      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

        <div className="flex items-center gap-3">
          <Clock size={20} className="text-cyan-400" />

          <h2 className="text-lg font-semibold text-white">
            Recent Activity
          </h2>
        </div>

        <div className="py-10 text-center">
          <Code2 size={32} className="mx-auto mb-3 text-slate-500" />

          <p className="font-medium text-slate-300">
            {history.length ? `${history.length} recorded scans and reviews` : "No repository activity yet"}
          </p>

          <p className="mt-2 text-sm text-slate-500">
            View completed scans in Repositories and Analytics.
          </p>
        </div>

      </section>

      <footer className="text-xs text-slate-500">
        CodeGuard AI · Developer Intelligence Platform
      </footer>

    </div>
  )
}
