import type { RepositoryReport } from './repository'

const STORAGE_KEY = 'codeguard-scan-history'
const MAX_HISTORY = 20

export interface SavedScan {
  id: string
  scannedAt: string
  report: RepositoryReport
}

export function getScanHistory(): SavedScan[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const data = raw ? JSON.parse(raw) : []

    return Array.isArray(data) ? data : []
  } catch {
    return []
  }
}

export function saveScan(report: RepositoryReport): SavedScan {
  const entry: SavedScan = {
    id: crypto.randomUUID(),
    scannedAt: new Date().toISOString(),
    report,
  }

  const history = [entry, ...getScanHistory()]
    .slice(0, MAX_HISTORY)

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(history)
  )

  window.dispatchEvent(new Event('codeguard-scan-updated'))

  return entry
}

export function clearScanHistory() {
  localStorage.removeItem(STORAGE_KEY)

  window.dispatchEvent(new Event('codeguard-scan-updated'))
}
