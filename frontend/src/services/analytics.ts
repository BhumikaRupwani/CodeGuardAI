import type {
  AnalyticsEntry,
  ScanType
} from './analyticsHistory'

export const scanLabels: Record<ScanType, string> = {
  code_review: 'Code Review',
  repository: 'Repository Analysis',
  dependency: 'Dependency Scan',
  repository_dependency: 'Repository Dependency Scan'
}

function average(values: number[]): number | null {
  if (!values.length) return null

  return Math.round(
    values.reduce((sum, value) => sum + value, 0)
    / values.length * 100
  ) / 100
}

export function calculateAnalytics(history: AnalyticsEntry[]) {
  const severityCounts: Record<string, number> = {
    critical: 0,
    high: 0,
    medium: 0,
    low: 0,
    unknown: 0,
    info: 0,
    none: 0
  }

  const scanCounts: Record<ScanType, number> = {
    code_review: 0,
    repository: 0,
    dependency: 0,
    repository_dependency: 0
  }

  let totalIssues = 0
  let partialScans = 0

  const scores: number[] = []
  const coverage: number[] = []

  for (const entry of history) {
    totalIssues += entry.totalIssues
    scanCounts[entry.type] += 1

    if (entry.partial === true) {
      partialScans += 1
    }

    if (entry.securityScore !== null) {
      scores.push(entry.securityScore)
    }

    if (entry.coverage !== null) {
      coverage.push(entry.coverage)
    }

    for (const [severity, count] of Object.entries(
      entry.severityCounts
    )) {
      const key = severity.toLowerCase()

      severityCounts[key] =
        (severityCounts[key] ?? 0) + count
    }
  }

  return {
    totalScans: history.length,
    totalIssues,
    criticalIssues: severityCounts.critical,
    highIssues: severityCounts.high,
    partialScans,
    averageSecurityScore: average(scores),
    averageCoverage: average(coverage),
    severityCounts,
    scanCounts
  }
}

export function getDailyTrends(history: AnalyticsEntry[]) {
  const days = new Map<string, {
    date: string
    scans: number
    issues: number
    critical: number
    high: number
  }>()

  for (const entry of history) {
    const date = entry.scannedAt.slice(0, 10)

    const day = days.get(date) ?? {
      date,
      scans: 0,
      issues: 0,
      critical: 0,
      high: 0
    }

    day.scans += 1
    day.issues += entry.totalIssues
    day.critical += entry.severityCounts.critical ?? 0
    day.high += entry.severityCounts.high ?? 0

    days.set(date, day)
  }

  return [...days.values()].sort(
    (a, b) => a.date.localeCompare(b.date)
  )
}

export function getRepositoryComparisons(
  history: AnalyticsEntry[]
) {
  const latest = new Map<string, AnalyticsEntry>()

  for (const entry of history) {
    if (entry.type !== 'repository') continue

    const key = entry.target.toLowerCase()
    const previous = latest.get(key)

    if (!previous || entry.scannedAt > previous.scannedAt) {
      latest.set(key, entry)
    }
  }

  return [...latest.values()]
    .map(entry => ({
      repository: entry.target,
      score: entry.securityScore,
      issues: entry.totalIssues,
      coverage: entry.coverage,
      partial: entry.partial,
      scannedAt: entry.scannedAt
    }))
    .sort((a, b) => b.issues - a.issues)
}

export function filterAnalyticsHistory(
  history: AnalyticsEntry[],
  type: ScanType | 'all' = 'all',
  days: number = 0
) {
  const cutoff = days > 0
    ? Date.now() - days * 86400000
    : 0

  return history.filter(entry => {
    const matchesType =
      type === 'all' || entry.type === type

    const matchesDate =
      new Date(entry.scannedAt).getTime() >= cutoff

    return matchesType && matchesDate
  })
}
