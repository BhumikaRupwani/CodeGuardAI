import { useEffect, useState } from 'react'

import {
  FileText,
  Download,
  FileSpreadsheet
} from 'lucide-react'

import {
  getAnalyticsHistory,
  ANALYTICS_EVENT
} from '../../services/analyticsHistory'

import type { ScanType } from '../../services/analyticsHistory'

import {
  calculateAnalytics,
  filterAnalyticsHistory,
  scanLabels
} from '../../services/analytics'

import { downloadCSV } from '../../services/reportExport'

export default function Reports() {
  const [history, setHistory] = useState(getAnalyticsHistory)
  const [type, setType] = useState<ScanType | 'all'>('all')
  const [days, setDays] = useState(0)
  const [exporting, setExporting] = useState(false)
  const [error, setError] = useState('')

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

  const filtered = filterAnalyticsHistory(history, type, days)
  const stats = calculateAnalytics(filtered)

  async function exportPDF() {
    setExporting(true)
    setError('')

    try {
      const { downloadPDF } = await import('../../services/pdfReport')
      downloadPDF(filtered)
    } catch {
      setError('Unable to generate PDF report. Please try again.')
    } finally {
      setExporting(false)
    }
  }

  function exportCSV() {
    setError('')

    try {
      downloadCSV(filtered)
    } catch {
      setError('Unable to generate CSV report. Please try again.')
    }
  }

  const metrics = [
    ['Total Scans', stats.totalScans],
    ['Reported Findings', stats.totalIssues],
    ['Critical Findings', stats.criticalIssues],
    ['Partial Scans', stats.partialScans]
  ]

  return (
    <div className="mx-auto max-w-[1600px] space-y-6">

      <header>
        <div className="flex items-center gap-3">
          <FileText size={30} className="text-cyan-400" />

          <h1 className="text-3xl font-bold text-white">
            Security Reports
          </h1>
        </div>

        <p className="mt-2 text-slate-400">
          Generate and download security intelligence reports.
        </p>
      </header>

      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

        <h2 className="mb-4 text-lg font-semibold text-white">
          Report Configuration
        </h2>

        <div className="flex flex-wrap gap-4">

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

        </div>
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

      <div className="grid gap-6 lg:grid-cols-2">

        <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

          <FileText size={36} className="mb-4 text-red-400" />

          <h2 className="text-xl font-semibold text-white">
            PDF Security Report
          </h2>

          <p className="my-4 text-sm text-slate-400">
            Professional report containing executive summary,
            severity distribution, repository comparisons,
            scan history and methodology.
          </p>

          <button
            onClick={exportPDF}
            disabled={!filtered.length || exporting}
            className="flex items-center gap-2 rounded-lg bg-cyan-600 px-5 py-3 font-medium text-white hover:bg-cyan-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Download size={18} />
            {exporting ? 'Generating PDF...' : 'Download PDF'}
          </button>

        </section>

        <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

          <FileSpreadsheet size={36} className="mb-4 text-green-400" />

          <h2 className="text-xl font-semibold text-white">
            CSV Data Export
          </h2>

          <p className="my-4 text-sm text-slate-400">
            Export structured security scan statistics for
            Microsoft Excel, Google Sheets and further analysis.
          </p>

          <button
            onClick={exportCSV}
            disabled={!filtered.length}
            className="flex items-center gap-2 rounded-lg bg-emerald-600 px-5 py-3 font-medium text-white hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Download size={18} />
            Download CSV
          </button>

        </section>

      </div>

      {error && (
        <p role="alert" className="text-sm text-red-400">
          {error}
        </p>
      )}

      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

        <h2 className="mb-5 text-lg font-semibold text-white">
          Report Preview ({filtered.length} records)
        </h2>

        {!filtered.length ? (
          <p className="text-slate-400">
            No scan records match the selected filters.
            Perform a scan or change the report configuration.
          </p>
        ) : (
          <div className="overflow-x-auto">

            <table className="w-full text-left text-sm">

              <thead className="border-b border-slate-700 text-slate-400">
                <tr>
                  {['Date', 'Scan Type', 'Target', 'Findings', 'Score', 'Status'].map(label => (
                    <th key={label} className="p-3">{label}</th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {filtered.map(entry => (
                  <tr
                    key={entry.id}
                    className="border-b border-slate-800 text-slate-300"
                  >
                    <td className="p-3">
                      {new Date(entry.scannedAt).toLocaleDateString()}
                    </td>

                    <td className="p-3">
                      {scanLabels[entry.type]}
                    </td>

                    <td className="p-3 text-white">
                      {entry.target}
                    </td>

                    <td className="p-3">
                      {entry.totalIssues}
                    </td>

                    <td className="p-3 text-cyan-400">
                      {entry.securityScore ?? 'N/A'}
                    </td>

                    <td className="p-3">
                      {entry.partial === null
                        ? 'N/A'
                        : entry.partial
                          ? 'Partial'
                          : 'Complete'}
                    </td>
                  </tr>
                ))}
              </tbody>

            </table>

          </div>
        )}

      </section>

      <p className="text-xs text-slate-500">
        Reports are generated locally from retained browser history.
        Findings may repeat across scans. Security scores are
        heuristic and do not constitute security certification.
      </p>

    </div>
  )
}
