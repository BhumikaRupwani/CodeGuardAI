import { recordCodeReview } from '../../services/analyticsHistory'
import AIReviewToggle from './AIReviewToggle'
import { analyzeCode as requestAnalysis } from '../../services/analysis'
import type { AnalysisResult } from '../../services/analysis'
import '../../services/monaco'
import { useRef, useState } from 'react'
import Editor from '@monaco-editor/react'

const languages = [
  'python',
  'javascript',
  'typescript',
  'java',
  'cpp',
  'c',
  'go',
  'rust',
  'sql',
]

const sampleCode = `def calculate_total(prices):
    total = 0

    for price in prices:
        total += price

    return total

print(calculate_total([100, 200, 300]))
`

export default function CodeReview() {
  const [language, setLanguage] = useState('python')
  const [aiReview, setAiReview] = useState(false)
  const [code, setCode] = useState(sampleCode)
  const [filename, setFilename] = useState('main.py')
  const [message, setMessage] = useState('')
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const fileInput = useRef<HTMLInputElement>(null)

  async function uploadFile(file: File) {
    if (file.size > 1024 * 1024) {
      setMessage('Maximum file size is 1 MB.')
      return
    }

    const extensions: Record<string, string> = {
      py: 'python',
      js: 'javascript',
      ts: 'typescript',
      java: 'java',
      cpp: 'cpp',
      c: 'c',
      go: 'go',
      rs: 'rust',
      sql: 'sql',
    }

    const extension = file.name.split('.').pop()?.toLowerCase()

    if (!extension || !extensions[extension]) {
      setMessage('Unsupported source code file.')
      return
    }

    try {
      setCode(await file.text())
      setFilename(file.name)
      setLanguage(extensions[extension])
      setMessage('')
    } catch {
      setMessage('Unable to read the selected file.')
    }
  }

  function analyzeCode() {
    if (!code.trim()) {
      setMessage('Please enter source code first.')
      return
    }

    setIsAnalyzing(true)
    setResult(null)
    setMessage('Analyzing source code...')

    void requestAnalysis(code, language, aiReview)
      .then((data) => {
        setResult(data)
      recordCodeReview(data, language)
        setMessage(`Analysis completed. ${data.total_issues} issue(s) detected.`)
      })
      .catch((error: Error) => {
        setMessage(error.message)
      })
      .finally(() => {
        setIsAnalyzing(false)
      })
  }

  return (
    <div className="mx-auto max-w-[1600px] space-y-6">

      <section>
        <p className="text-sm font-semibold text-cyan-400">
          DEVELOPER INTELLIGENCE
        </p>

        <h1 className="mt-2 text-3xl font-bold text-white">
          AI Code Review
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Review source code, identify potential issues
          and improve software quality.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ['Lines of Code', code.trim() ? code.split('\n').length : 0],
          ['Quality Score', 'Not analyzed'],
          ['Security Issues', 'Not analyzed'],
          ['Bug Detection', 'Not analyzed'],
        ].map(([label, value]) => (
          <div
            key={label}
            className="rounded-xl border border-slate-800 bg-[#0d1320] p-5"
          >
            <p className="text-sm text-slate-400">{label}</p>
            <h2 className="mt-3 text-xl font-bold text-white">
              {value}
            </h2>
          </div>
        ))}
      </section>

      <div className="grid gap-5 xl:grid-cols-[2fr_1fr]">

        <section className="min-w-0 overflow-hidden rounded-xl border border-slate-800 bg-[#0d1320]">

          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-4">

            <div>
              <h2 className="font-semibold text-white">
                Source Code Editor
              </h2>
              <p className="text-xs text-slate-400">
                {filename}
              </p>
            </div>

            <div className="flex flex-wrap gap-2">

              <select
                aria-label="Programming language"
                value={language}
                onChange={event => {
                  if (isAnalyzing) return
                  setLanguage(event.target.value)
                  setResult(null)
                  setMessage('')
                  setFilename(
                    event.target.value === 'javascript'
                      ? 'main.js'
                      : 'main.py'
                  )
                  setMessage('')
                }}
                className="rounded-lg border border-slate-700 bg-[#080c14] px-3 py-2 text-sm text-white"
              >
                {languages.map(item => (
                  <option key={item} value={item}>
                    {item.toUpperCase()}
                  </option>
                ))}
              </select>

              <input
                ref={fileInput}
                type="file"
                accept=".py,.js,.ts,.java,.cpp,.c,.go,.rs,.sql"
                hidden
                onChange={event => {
                  const file = event.target.files?.[0]
                  if (file) void uploadFile(file)
                  event.target.value = ''
                }}
              />

              <button
                onClick={() => fileInput.current?.click()}
                className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-white hover:bg-slate-800"
              >
                Upload File
              </button>

              <button
                onClick={() => {
                  setCode('')
                  setMessage('')
                }}
                className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-400 hover:text-white"
              >
                Clear
              </button>

            </div>
          </div>

          <Editor
            height="480px"
            language={language}
            theme="vs-dark"
            value={code}
            onChange={value => {
              setCode(value ?? '')
              setMessage('')
            }}
            options={{
              fontSize: 14,
              minimap: { enabled: false },
              automaticLayout: true,
              wordWrap: 'on',
              scrollBeyondLastLine: false,
              padding: { top: 16 },
              tabSize: 4,
            }}
          />

          <div className="flex justify-end border-t border-slate-800 p-4">
            <AIReviewToggle enabled={aiReview} onChange={setAiReview} />
<button
              onClick={analyzeCode}
              className="rounded-lg bg-cyan-600 px-6 py-3 text-sm font-semibold text-white hover:bg-cyan-500"
            >
              Analyze Code
            </button>
          </div>

        </section>

        <section className="space-y-4 rounded-xl border border-slate-800 bg-[#0d1320] p-5">

          <h2 className="text-lg font-bold text-white">
            Analysis Results
          </h2>

          <p className="text-sm text-slate-400">
            Results will appear here when the analysis
            engine is connected.
          </p>

          {[
            'Code Quality',
            'Bug Detection',
            'Security Vulnerabilities',
            'Performance Analysis',
            'AI Recommendations',
          ].map(item => (
            <div
              key={item}
              className="rounded-lg border border-slate-800 bg-[#080c14] p-4"
            >
              <h3 className="text-sm font-semibold text-white">
                {item}
              </h3>

              <p className="mt-2 text-xs text-slate-500">
                {isAnalyzing ? 'Analyzing...' : result ? 'Analysis completed' : 'Awaiting analysis'}
              </p>
            </div>
          ))}

        </section>

      </div>

      {result && (
        <section className="space-y-4 rounded-xl border border-slate-800 bg-[#080c14] p-5">
          <h2 className="text-xl font-bold text-white">
            Detected Issues ({result.total_issues})
          </h2>

          {result.issues.length === 0 && (
            <p className="text-emerald-400">
              No issues detected by the current analysis rules.
            </p>
          )}

          
{result.status === 'success' && (
  <div className="space-y-4">
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      {[
        {
          label: 'Total Issues',
          value: result.total_issues,
          color: 'text-cyan-400',
        },
        {
          label: 'High Severity',
          value: result.issues.filter(i => i.severity.toLowerCase() === 'high').length,
          color: 'text-red-400',
        },
        {
          label: 'Medium Severity',
          value: result.issues.filter(i => i.severity.toLowerCase() === 'medium').length,
          color: 'text-orange-400',
        },
        {
          label: 'Low Severity',
          value: result.issues.filter(i => i.severity.toLowerCase() === 'low').length,
          color: 'text-yellow-400',
        },
        {
          label: 'Security Issues',
          value: result.issues.filter(i => i.type.toLowerCase() === 'security').length,
          color: 'text-red-400',
        },
        {
          label: 'Detected Bugs',
          value: result.issues.filter(i => i.type.toLowerCase() === 'bug').length,
          color: 'text-orange-400',
        },
        {
          label: 'Quality Score (Estimate)',
          value: Math.max(0, 100 - result.issues.reduce(
            (score, issue) => score + (
              issue.severity.toLowerCase() === 'high' ? 15 :
              issue.severity.toLowerCase() === 'medium' ? 8 : 3
            ), 0
          )) + '%',
          color: 'text-emerald-400',
        },
      ].map(metric => (
        <div key={metric.label}
          className="rounded-xl border border-slate-800 bg-slate-900 p-4">
          <p className="text-xs text-slate-400">
            {metric.label}
          </p>
          <p className={`mt-2 text-3xl font-bold ${metric.color}`}>
            {metric.value}
          </p>
        </div>
      ))}
    </div>

    {result.total_issues === 0 && (
      <div className="rounded-xl border border-emerald-800 bg-emerald-950/30 p-4 text-emerald-400">
        Analysis successful. No issues detected by the current analysis rules.
      </div>
    )}
  </div>
)}

{result.issues.map((issue, index) => (
            <div key={index} className="rounded-lg border border-slate-700 p-4">
              <div className="flex justify-between">
                <span className="font-semibold text-white">
                  {issue.type}
                </span>
                <span className={
                  issue.severity === 'high'
                    ? 'text-red-400'
                    : 'text-yellow-400'
                }>
                  {issue.severity.toUpperCase()}
                </span>
              </div>
              <p className="mt-2 text-slate-300">
                {issue.message}
              </p>

{issue.recommendation && (
  <div className="mt-3 rounded-lg border border-emerald-900 bg-emerald-950/20 p-3">
    <p className="text-xs font-semibold text-emerald-400">
      Recommended Fix
    </p>
    <p className="mt-2 text-sm text-slate-300">
      {issue.recommendation}
    </p>

{issue.knowledge && (
  <div className="my-4 rounded-xl border border-cyan-500/30 bg-cyan-500/5 p-4">
    <div className="mb-3 flex flex-wrap items-center gap-2">
      <span className="rounded-md bg-cyan-500/20 px-3 py-1 text-xs font-bold text-cyan-300">
        {issue.knowledge.cwe_id}
      </span>
      <span className="font-semibold text-cyan-200">
        {issue.knowledge.title}
      </span>
    </div>

    <div className="space-y-3 text-sm">
      <div>
        <p className="font-semibold text-cyan-300">
          Vulnerability Explanation
        </p>
        <p>{issue.knowledge.explanation}</p>
      </div>

      <div>
        <p className="font-semibold text-amber-300">
          Potential Impact
        </p>
        <p>{issue.knowledge.impact}</p>
      </div>

      <div>
        <p className="font-semibold text-emerald-300">
          Recommended Solution
        </p>
        <p>{issue.knowledge.recommendation}</p>
      </div>

      <a
        href={issue.knowledge.reference}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-block text-cyan-400 hover:underline"
      >
        View MITRE CWE Reference ↗
      </a>
    </div>
  </div>
)}

{issue.suggested_fix && (
  <div className="mt-3 rounded-lg border border-slate-700 bg-slate-950 p-3">
    <div className="mb-3 flex items-center justify-between">
      <span className="text-xs font-semibold text-cyan-400">
        Suggested Code Example
      </span>

      <button
        type="button"
        className="rounded-md border border-cyan-800 bg-cyan-950 px-3 py-1 text-xs text-cyan-300 hover:bg-cyan-900"
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(
              issue.suggested_fix ?? ''
            )
            setMessage('Code copied to clipboard.')
          } catch {
            setMessage('Unable to copy. Please copy manually.')
          }
        }}
      >
        Copy Fix
      </button>
    </div>

    <pre className="overflow-x-auto whitespace-pre rounded-md bg-black/30 p-3 text-sm text-emerald-300">
      <code>{issue.suggested_fix}</code>
    </pre>
  </div>
)}

  </div>
)}

              <p className="mt-1 text-sm text-cyan-400">
                Line: {issue.line ?? 'Unknown'}
              </p>
            </div>
          ))}
        </section>
      )}

      {message && (
        <div
          role="status"
          className="rounded-lg border border-cyan-900 bg-cyan-950/20 p-4 text-sm text-cyan-400"
        >
          {message}
        </div>
      )}

    </div>
  )
}
