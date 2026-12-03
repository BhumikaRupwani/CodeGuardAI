import { saveScan } from '../../services/scanHistory'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { ScanLine } from 'lucide-react'

import { analyzeRepository } from '../../services/repository'
import type { RepositoryReport } from '../../services/repository'
import RepositorySecurityReport from './RepositorySecurityReport'

export default function RepositoryScanner() {
  const [url, setUrl] = useState('')
  const [maxFiles, setMaxFiles] = useState(10)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState<RepositoryReport | null>(null)

  async function scanRepository(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (loading) return

    setLoading(true)
    setError('')
    setReport(null)

    try {
      const result = await analyzeRepository(url.trim(), maxFiles)
      setReport(result)
      try {
        saveScan(result)
      } catch {
        setError('Scan completed, but history could not be saved.')
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Repository scan failed.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

        <div className="flex items-center gap-3">
          <ScanLine className="text-cyan-400" />
          <h2 className="text-xl font-bold text-white">
            Repository Security Scanner
          </h2>
        </div>

        <p className="mt-3 text-sm text-slate-400">
          Analyze public GitHub repositories for supported Python and
          JavaScript security issues without executing source code.
        </p>

        <form onSubmit={scanRepository} className="mt-5 space-y-4">
          <label htmlFor="scan-url" className="block text-sm text-slate-300">
            GitHub Repository URL
          </label>

          <input
            id="scan-url"
            type="url"
            required
            disabled={loading}
            value={url}
            onChange={event => setUrl(event.target.value)}
            placeholder="https://github.com/owner/repository"
            className="w-full rounded-lg border border-slate-700 bg-[#080c14] px-4 py-3 text-sm text-white outline-none focus:border-cyan-500"
          />

          <div className="flex flex-wrap items-center gap-4">
            <label htmlFor="scan-limit" className="text-sm text-slate-300">
              Maximum files
            </label>

            <select
              id="scan-limit"
              value={maxFiles}
              disabled={loading}
              onChange={event => setMaxFiles(Number(event.target.value))}
              className="rounded-lg border border-slate-700 bg-[#080c14] px-4 py-3 text-sm text-white"
            >
              {[5, 10, 20, 30, 50].map(limit => (
                <option key={limit} value={limit}>
                  {limit} files
                </option>
              ))}
            </select>

            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-cyan-600 px-5 py-3 text-sm font-semibold text-white hover:bg-cyan-500 disabled:opacity-50"
            >
              {loading ? 'Analyzing Repository...' : 'Analyze Repository'}
            </button>
          </div>
        </form>

        {loading && (
          <p role="status" className="mt-4 animate-pulse text-sm text-cyan-400">
            Retrieving and analyzing repository source files.
            Please wait...
          </p>
        )}

        {error && (
          <div role="alert" className="mt-4 rounded-lg border border-red-900 bg-red-950/30 p-4 text-sm text-red-400">
            {error}
          </div>
        )}
      </section>

      {report && <RepositorySecurityReport report={report} />}
    </div>
  )
}
