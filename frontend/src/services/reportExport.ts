import type { AnalyticsEntry } from './analyticsHistory'
import { scanLabels } from './analytics'

function escapeCSV(value: unknown): string {
  let text = String(value ?? '')

  // Prevent spreadsheet formula injection
  if (/^[\s]*[=+\-@]/.test(text) || /^[\t\r\n]/.test(text)) {
    text = "'" + text
  }

  return '"' + text.replace(/"/g, '""') + '"'
}

export function generateCSV(history: AnalyticsEntry[]): string {
  const headers = [
    'Scan ID',
    'Scan Date (UTC)',
    'Scan Type',
    'Target',
    'Total Findings',
    'Critical',
    'High',
    'Medium',
    'Low',
    'Info',
    'Unknown',
    'Security Score',
    'Coverage (%)',
    'Scan Status'
  ]

  const rows = history.map(entry => [
    entry.id,
    entry.scannedAt,
    scanLabels[entry.type],
    entry.target,
    entry.totalIssues,
    entry.severityCounts.critical ?? 0,
    entry.severityCounts.high ?? 0,
    entry.severityCounts.medium ?? 0,
    entry.severityCounts.low ?? 0,
    entry.severityCounts.info ?? 0,
    entry.severityCounts.unknown ?? 0,
    entry.securityScore ?? 'N/A',
    entry.coverage ?? 'N/A',
    entry.partial === null
      ? 'N/A'
      : entry.partial
        ? 'Partial'
        : 'Complete'
  ])

  return [headers, ...rows]
    .map(row => row.map(escapeCSV).join(','))
    .join('\r\n')
}

export function downloadCSV(history: AnalyticsEntry[]) {
  const csv = generateCSV(history)

  const blob = new Blob(
    ['\uFEFF', csv],
    { type: 'text/csv;charset=utf-8;' }
  )

  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')

  const date = new Date().toISOString().slice(0, 10)

  link.href = url
  link.download = `CodeGuardAI-Security-Report-${date}.csv`

  document.body.appendChild(link)
  link.click()
  link.remove()

  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
