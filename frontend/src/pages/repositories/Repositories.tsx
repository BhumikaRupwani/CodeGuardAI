import ScanHistory from './ScanHistory'
import { getScanHistory } from '../../services/scanHistory'
import RepositoryScanner from './RepositoryScanner'
import { useState, useEffect } from 'react'
import type { FormEvent } from 'react'
import {
  GitBranch,
  Plus,
  Search,
  Trash2,
  ExternalLink,
  FolderGit2,
  Clock,
  X,
  AlertCircle,
} from 'lucide-react'
import {
  getRepositories,
  saveRepositories,
  parseRepositoryUrl,
} from '../../services/repositories'
import type { Repository } from '../../types/repository'

export default function Repositories() {
  const [repositories, setRepositories] =
    useState<Repository[]>(getRepositories)


  const [scanHistory, setScanHistory] = useState(getScanHistory)

  useEffect(() => {
    const refresh = () => setScanHistory(getScanHistory())

    window.addEventListener('codeguard-scan-updated', refresh)
    window.addEventListener('storage', refresh)

    return () => {
      window.removeEventListener('codeguard-scan-updated', refresh)
      window.removeEventListener('storage', refresh)
    }
  }, [])

  const scannedRepositories = new Set(
    scanHistory
      .filter(scan => scan.report.summary.analyzed_files > 0)
      .map(scan => scan.report.repository.full_name.toLowerCase())
  )

  const [search, setSearch] = useState('')
  const [url, setUrl] = useState('')
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)

  const filtered = repositories.filter(repo =>
    `${repo.owner}/${repo.name}`
      .toLowerCase()
      .includes(search.toLowerCase())
  )

  function addRepository(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    try {
      const parsed = parseRepositoryUrl(url)

      if (repositories.some(
        repo => repo.url.toLowerCase() === parsed.url.toLowerCase()
      )) {
        throw new Error('This repository has already been added.')
      }

      const repository: Repository = {
        ...parsed,
        id: crypto.randomUUID(),
        addedAt: new Date().toISOString(),
        status: 'pending',
      }

      const updated = [...repositories, repository]

      saveRepositories(updated)
      setRepositories(updated)
      setUrl('')
      setShowForm(false)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to add repository.'
      )
    }
  }

  function removeRepository(id: string) {
    if (!window.confirm('Remove this repository from your workspace?')) {
      return
    }

    try {
      const updated = repositories.filter(repo => repo.id !== id)
      saveRepositories(updated)
      setRepositories(updated)
      setError('')
    } catch {
      setError('Unable to update repository storage.')
    }
  }

  return (
    <div className="mx-auto max-w-[1600px] space-y-6">

      <section className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-cyan-400">
            SOURCE CONTROL
          </p>

          <h1 className="mt-2 text-3xl font-bold text-white">
            Repositories
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Manage repositories in your developer workspace.
          </p>
        </div>

        <button
          onClick={() => {
            setError('')
            setShowForm(true)
          }}
          className="flex items-center gap-2 rounded-lg bg-cyan-600 px-5 py-3 text-sm font-semibold text-white hover:bg-cyan-500"
        >
          <Plus size={18} />
          Add Repository
        </button>
      </section>

      <section className="grid gap-4 sm:grid-cols-3">
        {[
          ['Total Repositories', repositories.length],
          ['Not Yet Scanned', repositories.filter(repo =>
            !scannedRepositories.has(
              `${repo.owner}/${repo.name}`.toLowerCase()
            )
          ).length],
          ['Saved Scans', scanHistory.filter(
            scan => scan.report.summary.analyzed_files > 0
          ).length],
        ].map(([label, value]) => (
          <div
            key={label}
            className="rounded-xl border border-slate-800 bg-[#0d1320] p-5"
          >
            <p className="text-sm text-slate-400">
              {label}
            </p>

            <h2 className="mt-3 text-3xl font-bold text-white">
              {value}
            </h2>
          </div>
        ))}
      </section>

      <RepositoryScanner />

      <ScanHistory />

      {showForm && (
        <section className="rounded-xl border border-cyan-900 bg-[#0d1320] p-6">

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <GitBranch className="text-cyan-400" />

              <h2 className="text-lg font-semibold text-white">
                Add GitHub Repository
              </h2>
            </div>

            <button
              aria-label="Close repository form"
              onClick={() => {
                setShowForm(false)
                setError('')
              }}
              className="text-slate-400 hover:text-white"
            >
              <X size={22} />
            </button>
          </div>

          <p className="mt-3 text-sm text-slate-400">
            Enter a GitHub repository URL to register it
            in your local workspace.
          </p>

          <form
            onSubmit={addRepository}
            className="mt-5 space-y-4"
          >
            <label
              htmlFor="repository-url"
              className="block text-sm text-slate-300"
            >
              Repository URL
            </label>

            <input
              id="repository-url"
              type="url"
              required
              value={url}
              onChange={event => setUrl(event.target.value)}
              placeholder="https://github.com/owner/repository"
              className="w-full rounded-lg border border-slate-700 bg-[#080c14] px-4 py-3 text-sm text-white outline-none focus:border-cyan-500"
            />

            <button
              type="submit"
              className="rounded-lg bg-cyan-600 px-5 py-3 text-sm font-semibold text-white hover:bg-cyan-500"
            >
              Add to Workspace
            </button>
          </form>
        </section>
      )}

      {error && (
        <div role="alert" className="flex items-center gap-2 rounded-lg border border-red-900 bg-red-950/30 p-3 text-sm text-red-400">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <section className="rounded-xl border border-slate-800 bg-[#0d1320] p-5">
        <div className="flex items-center gap-3 rounded-lg border border-slate-700 bg-[#080c14] px-4 py-3">
          <Search size={18} className="text-slate-500" />

          <input
            aria-label="Search repositories"
            value={search}
            onChange={event => setSearch(event.target.value)}
            placeholder="Search repositories..."
            className="w-full bg-transparent text-sm text-white outline-none"
          />
        </div>
      </section>

      {filtered.length === 0 ? (
        <section className="rounded-xl border border-dashed border-slate-700 bg-[#0d1320] px-6 py-16 text-center">
          <FolderGit2
            size={48}
            className="mx-auto mb-5 text-cyan-400"
          />

          <h2 className="text-xl font-semibold text-white">
            {repositories.length === 0
              ? 'No repositories added'
              : 'No matching repositories'}
          </h2>

          <p className="mt-3 text-sm text-slate-400">
            {repositories.length === 0
              ? 'Add your first GitHub repository to get started.'
              : 'Try searching with another repository name.'}
          </p>
        </section>
      ) : (
        <section className="grid gap-4 lg:grid-cols-2">

          {filtered.map(repo => (
            <article
              key={repo.id}
              className="rounded-xl border border-slate-800 bg-[#0d1320] p-6 hover:border-cyan-800"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="rounded-lg bg-cyan-500/10 p-3">
                  <GitBranch className="text-cyan-400" />
                </div>

                <span className="rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1 text-xs text-amber-400">
                  {scannedRepositories.has(
                    `${repo.owner}/${repo.name}`.toLowerCase()
                  ) ? 'Previously Scanned' : 'Not Yet Scanned'}
                </span>
              </div>

              <h2 className="mt-5 break-all text-lg font-bold text-white">
                {repo.name}
              </h2>

              <p className="mt-1 text-sm text-slate-400">
                {repo.owner}
              </p>

              <div className="mt-5 flex items-center gap-2 text-xs text-slate-500">
                <Clock size={14} />
                Added {new Date(repo.addedAt).toLocaleDateString()}
              </div>

              <div className="mt-5 flex items-center justify-between border-t border-slate-800 pt-4">
                <a
                  href={repo.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-sm text-cyan-400"
                >
                  View on GitHub
                  <ExternalLink size={14} />
                </a>

                <button
                  aria-label={`Remove ${repo.name}`}
                  onClick={() => removeRepository(repo.id)}
                  className="rounded-lg p-2 text-slate-500 hover:bg-red-500/10 hover:text-red-400"
                >
                  <Trash2 size={18} />
                </button>
              </div>
            </article>
          ))}

        </section>
      )}

      <p className="text-xs text-slate-500">
        Repositories are currently stored in this browser.
        Public repository scanning is available above. Private repository authentication is not yet supported.
      </p>

    </div>
  )
}
