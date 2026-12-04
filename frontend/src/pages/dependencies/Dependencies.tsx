import {
  recordDependencyScan,
  recordRepositoryDependencyScan
} from '../../services/analyticsHistory'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { ShieldCheck, ScanLine, Upload } from 'lucide-react'

import {
  scanDependencies,
  scanRepositoryDependencies,
  scanDependencyLicenses
} from '../../services/dependencies'
import type {
  DependencyReport,
  RepositoryDependencyReport,
  LicenseReport
} from '../../services/dependencies'

import DependencySecurityReport from './DependencySecurityReport'

export default function Dependencies() {
  const [mode, setMode] = useState<
  'manifest' | 'repository' | 'license'
>('manifest')
  const [filename, setFilename] = useState('requirements.txt')
  const [content, setContent] = useState('')
  const [url, setUrl] = useState('')
  const [maxPackages, setMaxPackages] = useState(10)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState<DependencyReport | null>(null)
  const [repositoryReport, setRepositoryReport] =
    useState<RepositoryDependencyReport | null>(null)
const [licenseReport, setLicenseReport] =
  useState<LicenseReport | null>(null)
  async function uploadFile(file?: File) {
    if (!file) return

    setError('')

    if (file.size > 2000000) {
      setError('File exceeds the 2 MB size limit.')
      return
    }

    try {
      setFilename(file.name)
      setContent(await file.text())
    } catch {
      setError('Unable to read the selected file.')
    }
  }

  async function handleScan(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (loading) return

    setLoading(true)
    setError('')
    setReport(null)
    setRepositoryReport(null)
    setLicenseReport(null)

    try {
      if (mode === 'repository') {
        const result = await scanRepositoryDependencies(
          url.trim(),
          2,
          Math.min(maxPackages, 20)
        )

        setRepositoryReport(result)
        recordRepositoryDependencyScan(result)

      } else if (mode === 'manifest') {
        const result = await scanDependencies(
          filename,
          content,
          maxPackages
        )

        setReport(result)
        recordDependencyScan(result)

      } else {
        const result = await scanDependencyLicenses(
          filename,
          content,
          maxPackages
        )

        setLicenseReport(result)
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Dependency scan failed.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-[1600px] space-y-6">

      <header>
        <div className="flex items-center gap-3">
          <ShieldCheck size={30} className="text-cyan-400" />
          <h1 className="text-3xl font-bold text-white">
            Dependency Security
          </h1>
        </div>

        <p className="mt-2 text-slate-400">
          Detect vulnerable software packages and review
          security advisories and available patches.
        </p>
      </header>

      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">

        <div className="mb-6 flex flex-wrap gap-3">
          {(['manifest', 'repository', 'license'] as const).map(item => (
            <button
              key={item}
              disabled={loading}
              onClick={() => {
                setMode(item)
                setError('')
                setReport(null)
                setRepositoryReport(null)
              }}
              className={`rounded-lg border px-5 py-3 text-sm font-medium ${
                mode === item
                  ? 'border-cyan-500 bg-cyan-950/40 text-cyan-400'
                  : 'border-slate-700 text-slate-400'
              }`}
            >
              {item === 'manifest'
                ? 'Manifest Scanner'
                : item === 'repository'
                  ? 'GitHub Repository Scanner'
                  : 'License Compliance Scanner'}
            </button>
          ))}
        </div>

        <form onSubmit={handleScan} className="space-y-5">

          {mode !== 'repository' ? (
            <>
              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Manifest Filename
                </label>

                <input
                  value={filename}
                  onChange={event => setFilename(event.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-white"
                />
              </div>

              <label className="flex cursor-pointer items-center gap-3 rounded-lg border border-dashed border-slate-700 p-4 text-sm text-slate-400">
                <Upload size={20} />
                Upload a dependency manifest

                <input
                  type="file"
                  accept=".txt,.json"
                  className="hidden"
                  disabled={loading}
                  onChange={event => {
                    void uploadFile(event.target.files?.[0])
                  }}
                />
              </label>

              <textarea
                value={content}
                onChange={event => setContent(event.target.value)}
                required
                maxLength={2000000}
                rows={12}
                placeholder={'django==2.2.0\nrequests==2.31.0'}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-4 font-mono text-sm text-slate-200"
              />
            </>
          ) : (
            <div>
              <label className="mb-2 block text-sm text-slate-300">
                Public GitHub Repository URL
              </label>

              <input
                type="url"
                value={url}
                onChange={event => setUrl(event.target.value)}
                required
                placeholder="https://github.com/owner/repository"
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-white"
              />

              <p className="mt-2 text-xs text-slate-500">
                Scans up to two supported dependency manifests
                from the default branch.
              </p>
            </div>
          )}

          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Maximum Package Queries Per Manifest
            </label>

            <select
              value={maxPackages}
              onChange={event => setMaxPackages(Number(event.target.value))}
              className="rounded-lg border border-slate-700 bg-slate-950 p-3 text-white"
            >
              {(mode === 'repository'
                ? [5, 10, 20]
                : [5, 10, 20, 50, 100]
              ).map(value => (
                <option key={value} value={value}>
                  {value} packages
                </option>
              ))}
            </select>
          </div>

          <p className="text-xs text-slate-500">
            Package names and versions are checked against
            the external OSV vulnerability database.
          </p>

          <button
            type="submit"
            disabled={loading}
            className="flex items-center gap-2 rounded-lg bg-cyan-600 px-6 py-3 font-semibold text-white hover:bg-cyan-500 disabled:opacity-50"
          >
            <ScanLine size={18} />
            {loading ? 'Scanning Dependencies...' : 'Start Security Scan'}
          </button>

          {loading && (
            <p role="status" className="text-sm text-cyan-400">
              Retrieving security advisories. Large scans may take several minutes.
            </p>
          )}

          {error && (
            <p role="alert" className="rounded-lg border border-red-900 bg-red-950/20 p-4 text-red-400">
              {error}
            </p>
          )}
        </form>
      </section>

      {report && (
        <DependencySecurityReport report={report} />
      )}

      {repositoryReport && (
        <section className="space-y-6">

          <div className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
            <h2 className="text-xl font-bold text-white">
              {repositoryReport.repository.full_name}
            </h2>

            <p className="mt-2 text-sm text-slate-400">
              Branch: {repositoryReport.repository.default_branch}
            </p>

            <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {[
                ['Scanned Manifests', repositoryReport.summary.scanned_manifests],
                ['Dependencies', repositoryReport.summary.total_dependencies],
                ['Vulnerabilities', repositoryReport.summary.total_vulnerabilities],
                ['Coverage', `${repositoryReport.summary.coverage_percent}%`]
              ].map(([label, value]) => (
                <div key={label} className="rounded-lg border border-slate-700 p-4">
                  <p className="text-sm text-slate-400">{label}</p>
                  <p className="mt-2 text-2xl font-bold text-white">
                    {value}
                  </p>
                </div>
              ))}
            </div>

            {repositoryReport.summary.partial_scan && (
              <p className="mt-4 text-sm text-amber-400">
                Partial repository scan. Coverage applies to processed manifests only.
              </p>
            )}

            {repositoryReport.errors.map((item, index) => (
              <p key={index} className="mt-3 text-sm text-red-400">
                {item.path}: {item.error}
              </p>
            ))}
          </div>

          {repositoryReport.manifests.map((manifest, index) => (
            <DependencySecurityReport
              key={`${manifest.filename}-${index}`}
              report={manifest}
            />
          ))}
        </section>
      )}

      {licenseReport && (
        <section className="space-y-6 rounded-xl border border-slate-800 bg-[#0d1320] p-6">
          <h2 className="text-2xl font-bold text-white">
            License Compliance Report
          </h2>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {[
              ['Total Packages', licenseReport.summary.total_packages],
              ['Identified', licenseReport.summary.identified_licenses],
              ['Unknown', licenseReport.summary.unknown_licenses],
              ['Requires Review', licenseReport.summary.packages_requiring_review],
              ['Coverage', `${licenseReport.summary.coverage_percent}%`]
            ].map(([label, value]) => (
              <div key={String(label)} className="rounded-lg border border-slate-700 p-4">
                <p className="text-sm text-slate-400">{label}</p>
                <p className="mt-2 text-2xl font-bold text-white">{value}</p>
              </div>
            ))}
          </div>

          <h3 className="text-lg font-semibold text-white">Package Licenses</h3>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-slate-400">
                <tr>
                  <th className="p-3">Package</th>
                  <th className="p-3">Version</th>
                  <th className="p-3">License</th>
                  <th className="p-3">Category</th>
                  <th className="p-3">Risk</th>
                </tr>
              </thead>
              <tbody>
                {licenseReport.packages.map((item, index) => (
                  <tr key={`${item.package}-${index}`} className="border-t border-slate-800">
                    <td className="p-3 text-white">{item.package}</td>
                    <td className="p-3 text-slate-400">{item.version ?? 'Unknown'}</td>
                    <td className="p-3 text-slate-300">{item.spdx_id ?? item.license ?? 'Unknown'}</td>
                    <td className="p-3 text-slate-300">{item.category}</td>
                    <td className="p-3 text-amber-400">{item.risk}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h3 className="text-lg font-semibold text-white">
            Compliance Findings ({licenseReport.findings.length})
          </h3>

          {licenseReport.findings.map((item, index) => (
            <div key={`${item.package}-${index}`} className="rounded-lg border border-amber-900 p-4">
              <p className="font-semibold text-white">{item.package}</p>
              <p className="mt-1 text-sm text-slate-300">{item.finding}</p>
            </div>
          ))}
        </section>
      )}

    </div>
  )
}
