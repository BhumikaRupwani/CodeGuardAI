import { ChartNoAxesCombined } from 'lucide-react'

export default function QualityTrend() {
  return (
    <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-6">
      <h2 className="text-lg font-semibold text-white">
        Code Quality Trends
      </h2>

      <p className="mt-1 text-sm text-slate-400">
        Track software quality across repository scans.
      </p>

      <div className="relative mt-6 flex h-64 items-center justify-center overflow-hidden rounded-lg border border-slate-800">
        <div
          className="absolute inset-0 opacity-30"
          style={{
            backgroundImage:
              'linear-gradient(#334155 1px, transparent 1px), linear-gradient(90deg, #334155 1px, transparent 1px)',
            backgroundSize: '40px 40px',
          }}
        />

        <div className="relative z-10 rounded-xl bg-[#0d1320] p-6 text-center">
          <ChartNoAxesCombined
            size={38}
            className="mx-auto mb-3 text-cyan-400"
          />

          <h3 className="font-medium text-white">
            No scan data available
          </h3>

          <p className="mt-2 text-sm text-slate-400">
            Connect and scan a repository to view trends.
          </p>
        </div>
      </div>
    </section>
  )
}
