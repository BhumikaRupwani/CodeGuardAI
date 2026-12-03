import type {
  DependencyReport
} from '../../services/dependencies'

interface Props {
  report: DependencyReport
}

const severityColors: Record<string, string> = {
  Critical: 'text-red-500',
  High: 'text-orange-400',
  Medium: 'text-amber-400',
  Low: 'text-green-400',
  Unknown: 'text-slate-400',
  None: 'text-slate-400'
}

const severityBarColors: Record<string, string> = {
  Critical: 'bg-red-500',
  High: 'bg-orange-500',
  Medium: 'bg-amber-500',
  Low: 'bg-green-500',
  Unknown: 'bg-slate-500',
  None: 'bg-slate-600'
}

export default function DependencySecurityReport({ report }: Props) {
  const { summary, dependencies } = report

  const metrics = [
    ['Dependencies', summary.total_dependencies],
    ['Scanned Packages', summary.scanned_packages],
    ['Vulnerable Packages', summary.vulnerable_packages],
    ['Known Vulnerabilities', summary.total_vulnerabilities],
    ['Unresolved Packages', summary.unresolved_packages],
    ['Scan Coverage', `${summary.coverage_percent}%`]
  ]

  return (
    <div className="space-y-6">

      <div className="rounded-xl border border-slate-800 bg-[#0d1320] p-5">
        <h2 className="text-lg font-semibold text-white">
          {report.filename}
        </h2>

        <p className="mt-1 text-sm text-slate-400">
          Vulnerability intelligence powered by OSV
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {metrics.map(([label, value]) => (
          <div
            key={label}
            className="rounded-xl border border-slate-800 bg-[#0d1320] p-5"
          >
            <p className="text-sm text-slate-400">{label}</p>
            <p className="mt-2 text-3xl font-bold text-white">
              {value}
            </p>
          </div>
        ))}
      </div>

      {summary.partial_scan && (
        <div className="rounded-xl border border-amber-900 bg-amber-950/20 p-4 text-sm text-amber-400">
          Partial scan: some dependencies could not be checked.
          Unscanned packages should not be considered secure.
        </div>
      )}

      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
        <h3 className="mb-5 font-semibold text-white">
          Vulnerability Severity
        </h3>

        {['Critical', 'High', 'Medium', 'Low', 'Unknown', 'None'].map(level => {
          const count = summary.severity_counts[level] ?? 0

          const percentage = summary.total_vulnerabilities
            ? count / summary.total_vulnerabilities * 100
            : 0

          return (
            <div key={level} className="mb-4">
              <div className="mb-2 flex justify-between text-sm">
                <span className={severityColors[level]}>
                  {level}
                </span>
                <span className="text-slate-300">{count}</span>
              </div>

              <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                <div
                  className={`h-full rounded-full ${severityBarColors[level]}`}
                  style={{ width: `${percentage}%` }}
                />
              </div>
            </div>
          )
        })}
      </section>

      <section className="space-y-3">
        <h3 className="text-lg font-semibold text-white">
          Package Security Details
        </h3>

        {[...dependencies]
          .sort((a, b) => b.vulnerability_count - a.vulnerability_count)
          .map((dependency, index) => (
            <details
              key={`${dependency.name}-${index}`}
              className="rounded-xl border border-slate-800 bg-[#0d1320] p-5"
            >
              <summary className="cursor-pointer text-slate-200">
                <span className="font-semibold">
                  {dependency.name}
                </span>

                <span className="ml-3 text-sm text-slate-400">
                  {dependency.version ?? dependency.constraint ?? 'Unresolved'}
                </span>

                <span className={`ml-3 text-sm ${
                  dependency.vulnerability_count
                    ? 'text-red-400'
                    : 'text-slate-400'
                }`}>
                  {dependency.status === 'unresolved'
                    ? 'Version unresolved - not scanned'
                    : dependency.status === 'scan_failed'
                    ? 'Scan failed'
                    : dependency.status === 'scan_limit_reached'
                    ? 'Not scanned - limit reached'
                    : `${dependency.vulnerability_count} known vulnerabilities`}
                </span>
              </summary>

              <p className="mt-3 text-sm text-slate-400">
                Status: {dependency.status.replace(/_/g, ' ')}
              </p>

              {dependency.vulnerabilities.map(vulnerability => (
                <div
                  key={vulnerability.id}
                  className="mt-4 rounded-lg border border-slate-700 bg-slate-900/50 p-4"
                >
                  <div className="flex flex-wrap justify-between gap-3">
                    <h4 className="font-semibold text-white">
                      {vulnerability.id}
                    </h4>

                    <span className={
                      severityColors[vulnerability.severity]
                      ?? 'text-slate-400'
                    }>
                      {vulnerability.severity}
                      {' | CVSS: '}
                      {vulnerability.cvss_score ?? 'N/A'}
                    </span>
                  </div>

                  <p className="mt-3 text-sm text-slate-300">
                    {vulnerability.summary}
                  </p>

                  <p className="mt-2 text-sm text-cyan-400">
                    {vulnerability.cve_ids.join(', ') || 'No CVE assigned'}
                  </p>

                  <div className="mt-4 rounded-lg border border-emerald-900 bg-emerald-950/20 p-3">
                    <p className="font-medium text-emerald-400">
                      Recommended Action
                    </p>

                    <p className="mt-2 text-sm text-slate-300">
                      {vulnerability.upgrade.recommendation}
                    </p>
                  </div>

                  <a
                    href={`https://osv.dev/vulnerability/${encodeURIComponent(vulnerability.id)}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-4 inline-block text-sm text-cyan-400 hover:underline"
                  >
                    View Security Advisory
                  </a>
                </div>
              ))}
            </details>
          ))}
      </section>

      {report.errors.length > 0 && (
        <section className="rounded-xl border border-red-900 p-4">
          <h3 className="font-semibold text-red-400">
            Scan Errors
          </h3>

          {report.errors.map((error, index) => (
            <p key={index} className="mt-2 text-sm text-slate-400">
              {error.package}: {error.error}
            </p>
          ))}
        </section>
      )}

      <p className="text-xs text-slate-500">
        Results reflect known OSV advisories at scan time.
        Absence of reported vulnerabilities does not guarantee security.
      </p>
    </div>
  )
}
