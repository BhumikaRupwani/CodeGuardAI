import { ChartNoAxesCombined } from 'lucide-react'
import { getScanHistory } from '../../services/scanHistory'

export default function QualityTrend() {
  const scans = getScanHistory()
    .filter(entry => entry.report.security.score != null)
    .slice(0, 10)
    .reverse()

  return (
    <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
      <h2 className="text-lg font-semibold text-white">
        Security Score Trends
      </h2>

      <p className="mt-1 text-sm text-slate-400">
        Security scores from your latest repository scans.
      </p>

      {scans.length === 0 ? (
        <div className="mt-6 flex h-64 flex-col items-center justify-center rounded-lg border border-slate-800">
          <ChartNoAxesCombined
            size={38}
            className="mb-3 text-cyan-400"
          />
          <h3 className="font-medium text-white">
            No scan data available
          </h3>
          <p className="mt-2 text-sm text-slate-400">
            Scan a repository to view security trends.
          </p>
        </div>
      ) : (
        <div className="mt-6">
          <div className="flex h-64 gap-3">
            <div className="flex flex-col justify-between pb-8 text-xs text-slate-500">
              {[100, 75, 50, 25, 0].map(value => (
                <span key={value}>{value}</span>
              ))}
            </div>

            <div className="flex flex-1 items-end justify-around gap-3 rounded-lg border border-slate-800 px-3 pt-6">
              {scans.map(entry => {
                const score = entry.report.security.score ?? 0

                return (
                  <div
                    key={entry.id}
                    className="flex h-full min-w-0 flex-1 flex-col items-center"
                    title={`${entry.report.repository.full_name}: ${score}/100`}
                  >
                    <div className="flex min-h-0 w-full flex-1 flex-col justify-end">
                      <div
                        className="relative mx-auto w-full max-w-12 rounded-t-md bg-cyan-500/70 hover:bg-cyan-400"
                        style={{ height: `${Math.max(0, Math.min(100, score))}%` }}
                      >
                        <span className="absolute -top-5 left-1/2 -translate-x-1/2 text-xs font-semibold text-cyan-300">
                          {score}
                        </span>
                      </div>
                    </div>

                    <span className="flex h-8 items-center text-[10px] text-slate-400">
                      {new Date(entry.scannedAt).toLocaleDateString(
                        'en-GB',
                        { day: 'numeric', month: 'short' }
                      )}
                    </span>
                  </div>
                )
              })}
            </div>
          </div>

          <p className="mt-4 text-xs text-slate-500">
            Latest {scans.length} scored scans. Scores apply only
            to analyzed files and may represent different repositories.
          </p>
        </div>
      )}
    </section>
  )
}
