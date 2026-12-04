import { useEffect, useState } from 'react'
import {
  ShieldCheck,
  Code2,
  Activity,
  Server,
  GitBranch,
  RefreshCw,
} from 'lucide-react'
import { getSystemHealth } from '../../services/api'
import type { HealthResponse } from '../../services/api'

function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [loading, setLoading] = useState(true)

  async function checkHealth() {
    setLoading(true)
    try {
      const data = await getSystemHealth()
      setHealth(data)
    } catch {
      setHealth(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const initialTimer = setTimeout(checkHealth, 0)
    const timer = setInterval(checkHealth, 30000)

    return () => {
      clearTimeout(initialTimer)
      clearInterval(timer)
    }
  }, [])

  const connected = health?.status === 'healthy'

  return (
    <div className="min-h-screen bg-[#080c14] text-slate-200">
      <header className="border-b border-slate-800 px-6 py-5">
        <div className="mx-auto flex max-w-6xl items-center justify-between">
          <div className="flex items-center gap-3">
            <ShieldCheck className="h-9 w-9 text-cyan-400" />
            <div>
              <h1 className="text-xl font-bold">CodeGuard AI</h1>
              <p className="text-xs text-slate-500">
                Developer Intelligence Platform
              </p>
            </div>
          </div>

          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs">
            v{health?.version ?? '0.1.0'}
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-16">
        <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-cyan-900 bg-cyan-950/30 px-4 py-2 text-sm text-cyan-400">
          <Activity size={16} />
          Platform Foundation
        </div>

        <h2 className="max-w-3xl text-4xl font-bold leading-tight md:text-6xl">
          Build better code.
          <span className="block text-cyan-400">
            Ship with confidence.
          </span>
        </h2>

        <p className="mt-5 max-w-2xl text-lg text-slate-400">
          Intelligent code review, software quality analysis,
          security scanning and developer automation.
        </p>

        <div className="mt-12 grid gap-5 md:grid-cols-3">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-6">
            <Server className="mb-4 text-cyan-400" />
            <p className="text-sm text-slate-400">Backend Status</p>
            <h3 className={`mt-2 text-xl font-bold ${
              connected ? 'text-green-400' : 'text-amber-400'
            }`}>
              {loading ? 'Checking...' : connected ? 'Connected' : 'Offline'}
            </h3>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-6">
            <Code2 className="mb-4 text-cyan-400" />
            <p className="text-sm text-slate-400">API Version</p>
            <h3 className="mt-2 text-xl font-bold">
              {health?.version ?? 'Unavailable'}
            </h3>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-6">
            <GitBranch className="mb-4 text-cyan-400" />
            <p className="text-sm text-slate-400">Environment</p>
            <h3 className="mt-2 text-xl font-bold capitalize">
              {health?.environment ?? 'Unavailable'}
            </h3>
          </div>
        </div>

        <div className="mt-8 rounded-xl border border-slate-800 bg-slate-900/60 p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-lg font-semibold">System Health</h3>
              <p className="mt-1 text-sm text-slate-400">
                Live communication with the CodeGuard AI backend.
              </p>
            </div>

            <button
              onClick={checkHealth}
              disabled={loading}
              className="flex items-center gap-2 rounded-lg bg-cyan-600 px-4 py-2 font-medium text-white hover:bg-cyan-500 disabled:opacity-50"
            >
              <RefreshCw size={16} />
              Refresh Status
            </button>
          </div>

          <pre className="mt-5 overflow-auto rounded-lg bg-[#080c14] p-4 text-sm text-green-400">
            {JSON.stringify(
              health ?? { status: loading ? 'checking' : 'offline' },
              null,
              2
            )}
          </pre>
        </div>

        <footer className="mt-12 text-sm text-slate-500">
          CodeGuard AI — Phase 1 Foundation
        </footer>
      </main>
    </div>
  )
}

export default App
