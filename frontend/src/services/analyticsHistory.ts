import { getScanHistory } from './scanHistory'

import type { AnalysisResult } from './analysis'

import type {
  DependencyReport,
  RepositoryDependencyReport
} from './dependencies'

const STORAGE_KEY = 'codeguard-analytics-history'
const MAX_HISTORY = 100

export const ANALYTICS_EVENT = 'codeguard-analytics-updated'

export type ScanType =
  | 'code_review'
  | 'repository'
  | 'dependency'
  | 'repository_dependency'

export interface AnalyticsEntry {
  id: string
  scannedAt: string
  type: ScanType
  target: string
  totalIssues: number
  severityCounts: Record<string, number>
  securityScore: number | null
  coverage: number | null
  partial: boolean | null
}

function normalizeSeverity(
  counts: Record<string, number>
): Record<string, number> {
  const result: Record<string, number> = {}

  for (const [severity, count] of Object.entries(counts)) {
    const key = severity.toLowerCase()

    result[key] = (result[key] ?? 0) + count
  }

  return result
}

function getLocalHistory(): AnalyticsEntry[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const data = raw ? JSON.parse(raw) : []

    return Array.isArray(data) ? data : []
  } catch {
    return []
  }
}

function saveEntry(
  entry: Omit<AnalyticsEntry, 'id' | 'scannedAt'>
): boolean {
  try {
    const record: AnalyticsEntry = {
      ...entry,
      id: crypto.randomUUID(),
      scannedAt: new Date().toISOString()
    }

    const history = [
      record,
      ...getLocalHistory()
    ].slice(0, MAX_HISTORY)

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(history)
    )

    window.dispatchEvent(new Event(ANALYTICS_EVENT))

    return true
  } catch {
    console.warn('Unable to save analytics history')
    return false
  }
}

export function recordCodeReview(
  result: AnalysisResult,
  language: string
): boolean {
  const counts: Record<string, number> = {}

  for (const issue of result.issues) {
    const severity = issue.severity.toLowerCase()

    counts[severity] = (counts[severity] ?? 0) + 1
  }

  return saveEntry({
    type: 'code_review',
    target: `${language} code review`,
    totalIssues: result.total_issues,
    severityCounts: counts,
    securityScore: null,
    coverage: null,
    partial: null
  })
}

export function recordDependencyScan(
  report: DependencyReport
): boolean {
  return saveEntry({
    type: 'dependency',
    target: report.filename,
    totalIssues: report.summary.total_vulnerabilities,
    severityCounts: normalizeSeverity(
      report.summary.severity_counts
    ),
    securityScore: null,
    coverage: report.summary.coverage_percent,
    partial: report.summary.partial_scan
  })
}

export function recordRepositoryDependencyScan(
  report: RepositoryDependencyReport
): boolean {
  return saveEntry({
    type: 'repository_dependency',
    target: report.repository.full_name,
    totalIssues: report.summary.total_vulnerabilities,
    severityCounts: normalizeSeverity(
      report.summary.severity_counts
    ),
    securityScore: null,
    coverage: report.summary.coverage_percent,
    partial: report.summary.partial_scan
  })
}

export function getAnalyticsHistory(): AnalyticsEntry[] {
  const repositoryHistory: AnalyticsEntry[] =
    getScanHistory().map(entry => ({
      id: entry.id,
      scannedAt: entry.scannedAt,
      type: 'repository',
      target: entry.report.repository.full_name,
      totalIssues: entry.report.summary.total_issues,
      severityCounts: normalizeSeverity(
        entry.report.summary.severity_counts
      ),
      securityScore: entry.report.security.score,
      coverage: entry.report.security.coverage_percent,
      partial: entry.report.summary.partial_analysis
    }))

  return [
    ...getLocalHistory(),
    ...repositoryHistory
  ].sort(
    (a, b) =>
      new Date(b.scannedAt).getTime() -
      new Date(a.scannedAt).getTime()
  )
}

export function clearAnalyticsHistory() {
  localStorage.removeItem(STORAGE_KEY)

  window.dispatchEvent(new Event(ANALYTICS_EVENT))
}
