import { useEffect, useMemo, useState } from 'react'
import { BarChart3 } from 'lucide-react'

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts'

import {
  getAnalyticsHistory,
  ANALYTICS_EVENT
} from '../../services/analyticsHistory'

import type { ScanType } from '../../services/analyticsHistory'

import {
  calculateAnalytics,
  getDailyTrends,
  getRepositoryComparisons,
  filterAnalyticsHistory,
  scanLabels
} from '../../services/analytics'

const tooltipStyle = {
  backgroundColor: '#0f172a',
  border: '1px solid #334155',
  borderRadius: '8px',
  color: '#ffffff'
}

export default function Analytics() {
  const [history, setHistory] = useState(getAnalyticsHistory)
  const [type, setType] = useState<ScanType | 'all'>('all')
  const [days, setDays] = useState(0)

  useEffect(() => {
    const refresh = () => setHistory(getAnalyticsHistory())

    const events = [
      ANALYTICS_EVENT,
      'codeguard-scan-updated',
      'storage'
    ]

    events.forEach(event =>
      window.addEventListener(event, refresh)
    )

    return () => {
      events.forEach(event =>
        window.removeEventListener(event, refresh)
      )
    }
  }, [])

  const filtered = useMemo(
    () => filterAnalyticsHistory(history, type, days),
    [history, type, days]
  )

  const stats = calculateAnalytics(filtered)
  const trends = getDailyTrends(filtered)
  const repositories = getRepositoryComparisons(filtered)

  const severityData = Object.entries(stats.severityCounts)
    .map(([name, count]) => ({ name, count }))

  const scanData = Object.entries(stats.scanCounts)
    .map(([name, count]) => ({
      name: scanLabels[name as ScanType],
      count
    }))

  const metrics = [
    ['Total Scans', stats.totalScans],
    ['Reported Findings', stats.totalIssues],
    ['Critical Findings', stats.criticalIssues],
    ['High Severity Findings', stats.highIssues],
    ['Average Security Score', stats.averageSecurityScore ?? 'N/A'],
    ['Average Coverage', stats.averageCoverage === null
      ? 'N/A'
      : `${stats.averageCoverage}%`],
    ['Partial Scans', stats.partialScans]
  ]

  return (
    <div className="mx-auto max-w-[1600px] space-y-6">

      <header>
        <div className="flex items-center gap-3">
          <BarChart3 size={30} className="text-cyan-400" />
          <h1 className="text-3xl font-bold text-white">
            Security Analytics
          </h1>
        </div>

        <p className="mt-2 text-slate-400">
          Monitor security findings, scan activity and repository health.
        </p>
      </header>

      <section className="flex flex-wrap gap-4 rounded-xl border border-slate-800 bg-[#0d1320] p-5">

        <select
          aria-label="Scan type"
          value={type}
          onChange={event =>
            setType(event.target.value as ScanType | 'all')
          }
          className="rounded-lg border border-slate-700 bg-slate-950 p-3 text-white"
        >
          <option value="all">All Scan Types</option>

          {Object.entries(scanLabels).map(([key, label]) => (
            <option key={key} value={key}>{label}</option>
          ))}
        </select>

        <select
          aria-label="Date range"
          value={days}
          onChange={event => setDays(Number(event.target.value))}
          className="rounded-lg border border-slate-700 bg-slate-950 p-3 text-white"
        >
          <option value={0}>All Time</option>
          <option value={7}>Last 7 Days</option>
          <option value={30}>Last 30 Days</option>
          <option value={90}>Last 90 Days</option>
        </select>

      </section>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map(([label, value]) => (
          <div
            key={label}
            className="rounded-xl border border-slate-800 bg-[#0d1320] p-5"
          >
            <p className="text-sm text-slate-400">{label}</p>
            <p className="mt-3 text-3xl font-bold text-white">
              {value}
            </p>
          </div>
        ))}
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-700 p-10 text-center text-slate-400">
          No scan history available for the selected filters.
          Perform a security scan to generate analytics.
        </div>
      ) : (
        <>
          <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
            <h2 className="mb-5 text-lg font-semibold text-white">
              Historical Scan Activity
            </h2>

            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trends}>
                <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                <XAxis dataKey="date" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" allowDecimals={false} />
                <Tooltip contentStyle={tooltipStyle} />
                <Legend />

                <Line
                  type="monotone"
                  dataKey="scans"
                  name="Scans"
                  stroke="#06b6d4"
                  strokeWidth={3}
                />

                <Line
                  type="monotone"
                  dataKey="issues"
                  name="Findings"
                  stroke="#f97316"
                  strokeWidth={3}
                />
              </LineChart>
            </ResponsiveContainer>
          </section>

          <div className="grid gap-6 xl:grid-cols-2">

            <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
              <h2 className="mb-5 font-semibold text-white">
                Severity Distribution
              </h2>

              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={severityData}>
                  <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                  <XAxis dataKey="name" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" allowDecimals={false} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Bar dataKey="count" fill="#f97316" radius={[5, 5, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </section>

            <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
              <h2 className="mb-5 font-semibold text-white">
                Scan Type Distribution
              </h2>

              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={scanData} layout="vertical">
                  <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                  <XAxis type="number" stroke="#94a3b8" allowDecimals={false} />
                  <YAxis
                    type="category"
                    dataKey="name"
                    width={150}
                    stroke="#94a3b8"
                    tick={{ fontSize: 11 }}
                  />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Bar dataKey="count" fill="#06b6d4" radius={[0, 5, 5, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </section>

          </div>

          <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
            <h2 className="mb-5 font-semibold text-white">
              Repository Security Comparison
            </h2>

            {repositories.length === 0 ? (
              <p className="text-sm text-slate-400">
                No repository analysis records in the selected filters.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-700 text-slate-400">
                    <tr>
                      {['Repository', 'Score', 'Findings', 'Coverage', 'Status'].map(label => (
                        <th key={label} className="p-3">{label}</th>
                      ))}
                    </tr>
                  </thead>

                  <tbody>
                    {repositories.map(repo => (
                      <tr key={repo.repository} className="border-b border-slate-800 text-slate-300">
                        <td className="p-3 text-white">{repo.repository}</td>
                        <td className="p-3 text-cyan-400">{repo.score ?? 'N/A'}</td>
                        <td className="p-3">{repo.issues}</td>
                        <td className="p-3">{repo.coverage === null ? 'N/A' : `${repo.coverage}%`}</td>
                        <td className="p-3">{repo.partial ? 'Partial' : 'Complete'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

        </>
      )}

      <p className="text-xs text-slate-500">
        Analytics reflect retained browser scan history.
        Repeated findings may appear across multiple scans.
        Security scores are heuristic and depend on scan coverage.
      </p>

    </div>
  )
}
