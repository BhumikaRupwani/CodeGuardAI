import { useEffect, useState } from 'react'
import { History, Trash2, Eye } from 'lucide-react'

import {
  getScanHistory,
  clearScanHistory,
} from '../../services/scanHistory'

import type { SavedScan } from '../../services/scanHistory'
import RepositorySecurityReport from './RepositorySecurityReport'

export default function ScanHistory() {
  const [history, setHistory] = useState(getScanHistory)
  const [selected, setSelected] = useState<SavedScan | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const refresh = () => setHistory(getScanHistory())

    window.addEventListener('codeguard-scan-updated', refresh)
    window.addEventListener('storage', refresh)

    return () => {
      window.removeEventListener('codeguard-scan-updated', refresh)
      window.removeEventListener('storage', refresh)
    }
  }, [])

  function deleteHistory() {
    if (!window.confirm('Delete all saved repository scans?')) return

    try {
      clearScanHistory()
      setSelected(null)
      setError('')
    } catch {
      setError('Unable to clear scan history.')
    }
  }

  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <History className="text-cyan-400" />

            <h2 className="text-xl font-bold text-white">
              Repository Scan History
            </h2>
          </div>

          {history.length > 0 && (
            <button
              onClick={deleteHistory}
              className="flex items-center gap-2 rounded-lg border border-red-900 px-4 py-2 text-sm text-red-400 hover:bg-red-950/30"
            >
              <Trash2 size={16} />
              Clear History
            </button>
          )}
        </div>

        <p className="mt-3 text-sm text-slate-400">
          Review your latest 20 repository security scans.
          Reports are stored in this browser.
        </p>

        {error && (
          <p role="alert" className="mt-4 text-sm text-red-400">
            {error}
          </p>
        )}

        {history.length === 0 ? (
          <p className="mt-6 rounded-lg border border-dashed border-slate-700 p-6 text-center text-sm text-slate-400">
            No saved scans yet. Analyze a repository to get started.
          </p>
        ) : (
          <div className="mt-5 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-800 text-slate-400">
                <tr>
                  {['Repository', 'Date', 'Score', 'Issues', 'Coverage', 'Report'].map(label => (
                    <th key={label} className="whitespace-nowrap p-3">
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {history.map(scan => (
                  <tr key={scan.id}
                    className="border-b border-slate-800 text-slate-300">

                    <td className="p-3 font-medium text-white">
                      {scan.report.repository.full_name}
                    </td>

                    <td className="whitespace-nowrap p-3">
                      {new Date(scan.scannedAt).toLocaleString()}
                    </td>

                    <td className="p-3 text-cyan-400">
                      {scan.report.security.score ?? 'N/A'}
                    </td>

                    <td className="p-3">
                      {scan.report.summary.total_issues}
                    </td>

                    <td className="p-3">
                      {scan.report.security.coverage_percent}%
                    </td>

                    <td className="p-3">
                      <button
                        onClick={() => setSelected(scan)}
                        className="flex items-center gap-2 whitespace-nowrap rounded-lg border border-slate-700 px-3 py-2 text-cyan-400 hover:bg-slate-800"
                      >
                        <Eye size={16} />
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {selected && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-white">
              Saved Security Report
            </h3>

            <button
              onClick={() => setSelected(null)}
              className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800"
            >
              Close Report
            </button>
          </div>

          <RepositorySecurityReport report={selected.report} />
        </div>
      )}
    </div>
  )
}
