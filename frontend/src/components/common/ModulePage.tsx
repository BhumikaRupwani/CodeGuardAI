import { Construction } from 'lucide-react'

interface ModulePageProps {
  title: string
  description: string
}

export default function ModulePage({
  title,
  description,
}: ModulePageProps) {
  return (
    <section>
      <h1 className="text-3xl font-bold text-white">
        {title}
      </h1>

      <p className="mt-2 text-slate-400">
        {description}
      </p>

      <div className="mt-8 flex min-h-80 flex-col items-center justify-center rounded-2xl border border-dashed border-slate-700 bg-slate-900/40 p-8 text-center">
        <Construction
          size={48}
          className="mb-5 text-cyan-400"
        />

        <h2 className="text-xl font-semibold text-white">
          Module under development
        </h2>

        <p className="mt-3 max-w-md text-sm text-slate-400">
          This module will become available during
          the upcoming development phases.
        </p>

        <span className="mt-6 rounded-full border border-amber-500/30 bg-amber-500/10 px-4 py-2 text-xs text-amber-400">
          Planned Feature
        </span>
      </div>
    </section>
  )
}
