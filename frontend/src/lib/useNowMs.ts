import { useEffect, useState } from 'react'

/**
 * Tracks current epoch ms cleanly outside render so time-sensitive status badges stay pure and live.
 */
export function useNowMs(refreshMs = 30_000): number {
  const [nowMs, setNowMs] = useState<number>(() => Date.now())

  useEffect(() => {
    const id = window.setInterval(() => {
      setNowMs(Date.now())
    }, refreshMs)
    return () => window.clearInterval(id)
  }, [refreshMs])

  return nowMs
}
