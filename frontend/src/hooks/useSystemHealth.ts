import { useEffect, useState } from 'react'
import { getSystemHealth } from '../services/api'
import type { HealthResponse } from '../services/api'

export function useSystemHealth() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [latency, setLatency] = useState<number | null>(null)

  useEffect(() => {
    let active = true
    let pending = false

    async function refresh() {
      if (pending) return
      pending = true
      const start = performance.now()

      try {
        const data = await getSystemHealth()

        if (active) {
          setHealth(data)
          setLatency(Math.round(performance.now() - start))
        }
      } catch {
        if (active) {
          setHealth(null)
          setLatency(null)
        }
      } finally {
        pending = false
        if (active) setLoading(false)
      }
    }

    void refresh()

    const timer = setInterval(refresh, 30000)

    return () => {
      active = false
      clearInterval(timer)
    }
  }, [])

  return { health, loading, latency }
}
