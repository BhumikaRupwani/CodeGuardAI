import type { RepositoryReport } from '../../services/repository'

interface Props {
  report: RepositoryReport
}

export default function RepositorySecurityReport({ report }: Props) {
  const { repository, summary, security, files, errors } = report

  const metrics = [
    ['Security Score', security.score === null
      ? 'N/A' : `${security.score}/100`],
    ['Security Grade', security.grade],
    ['Risk Level', security.risk_level],
    ['Files Analyzed', summary.analyzed_files],
    ['Detected Issues', summary.total_issues],
    ['Scan Coverage', `${security.coverage_percent}%`],
  ]

  const severityColors: Record<string, string> = {
    critical: 'text-red-500',
    high: 'text-orange-400',
    medium: 'text-yellow-400',
    low: 'text-green-400',
    info: 'text-cyan-400',
    unknown: 'text-slate-400',
  }

  return (
    <section className="space-y-5 rounded-xl border border-slate-800 bg-[#0d1320] p-6">
      <div>
        <p className="text-sm font-medium text-cyan-400">
          SECURITY INTELLIGENCE
        </p>

        <h2 className="mt-2 break-all text-2xl font-bold text-white">
          {repository.full_name}
        </h2>

        <p className="mt-2 text-sm text-slate-400">
          {repository.description || 'Repository security analysis'}
        </p>

        <p className="mt-2 text-xs text-slate-500">
          Branch: {repository.default_branch} |
          Stars: {repository.stars} |
          Forks: {repository.forks}
        </p>
      </div>

      {security.partial_analysis && (
        <div className="rounded-lg border border-amber-800 bg-amber-500/10 p-4 text-sm text-amber-400">
          Partial analysis. Results apply only to successfully scanned
          supported files, not the entire repository.
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {metrics.map(([label, value]) => (
          <div key={label}
            className="rounded-xl border border-slate-800 bg-[#080c14] p-5">
            <p className="text-sm text-slate-400">{label}</p>
            <h3 className="mt-3 text-2xl font-bold text-white">
              {value}
            </h3>
          </div>
        ))}
      </div>

      <div className="rounded-xl border border-slate-800 p-5">
        <h3 className="mb-4 font-semibold text-white">
          Vulnerability Distribution
        </h3>

        {Object.entries(summary.severity_counts).length === 0 && (
          <p className="text-sm text-slate-400">
            No issues detected in analyzed files.
          </p>
        )}

        {Object.entries(summary.severity_counts).map(([severity, count]) => (
          <div key={severity} className="mb-4">
            <div className="mb-2 flex justify-between text-sm">
              <span className={`capitalize ${severityColors[severity] || 'text-slate-400'}`}>
                {severity}
              </span>
              <span className="text-white">{count}</span>
            </div>

            <div className="h-2 rounded-full bg-slate-800">
              <div
                className="h-2 rounded-full bg-cyan-500"
                style={{
                  width: `${count / Math.max(summary.total_issues, 1) * 100}%`
                }}
              />
            </div>
          </div>
        ))}
      </div>

      <div>
        <h3 className="mb-4 font-semibold text-white">
          File-Level Security Findings
        </h3>

        <div className="space-y-3">
          {[...files]
            .sort((a, b) => b.issue_count - a.issue_count)
            .map(file => (
              <details key={file.path}
                className="rounded-lg border border-slate-800 bg-[#080c14] p-4">

                <summary className="cursor-pointer break-all text-sm text-white">
                  {file.path}
                  <span className="ml-3 text-cyan-400">
                    {file.issue_count} issues
                  </span>
                </summary>

                <p className="mt-3 text-xs text-slate-400">
                  {file.language} | {file.lines} lines
                </p>

                {file.issues.length === 0 && (
                  <p className="mt-3 text-sm text-slate-400">
                    No issues detected.
                  </p>
                )}

                {file.issues.map((issue, index) => (
                  <div key={index}
                    className="mt-3 rounded-lg border border-slate-800 p-3">

                    <p className={`text-sm font-semibold ${severityColors[issue.severity.toLowerCase()] || 'text-slate-400'}`}>
                      {issue.severity.toUpperCase()} - {issue.type}
                    </p>

                    <p className="mt-2 break-words text-sm text-slate-300">
                      {issue.message}
                    </p>

                    {issue.line != null && (
                      <p className="mt-2 text-xs text-slate-500">
                        Line {issue.line}
                      </p>
                    )}
                  </div>
                ))}
              </details>
            ))}
        </div>
      </div>

      {errors.length > 0 && (
        <div className="rounded-lg border border-red-900 p-4">
          <h3 className="font-semibold text-red-400">
            Scan Errors ({errors.length})
          </h3>

          {errors.map((error, index) => (
            <p key={index}
              className="mt-2 break-all text-sm text-slate-400">
              {error.path}: {error.error}
            </p>
          ))}
        </div>
      )}

      <p className="text-xs text-slate-500">
        Security scores are based on supported static analysis rules.
        They do not guarantee repository security.
      </p>
    </section>
  )
}
