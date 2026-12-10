import React, { useCallback, useState } from 'react'
import { ActiveUserContext } from './useActiveUser'

const STORAGE_KEY = 'aulesmart_active_user_id'

function readStoredUserId(): number | null {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const parsed = Number.parseInt(raw, 10)
    return Number.isFinite(parsed) && parsed > 0 ? parsed : null
  } catch {
    return null
  }
}

export const ActiveUserProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [activeUserId, setActiveUserIdState] = useState<number | null>(() => readStoredUserId())

  const setActiveUserId = useCallback((userId: number) => {
    setActiveUserIdState(userId)
    try {
      window.localStorage.setItem(STORAGE_KEY, String(userId))
    } catch {
      // Ignore storage quota or privacy-mode failures.
    }
  }, [])

  const clearActiveUser = useCallback(() => {
    setActiveUserIdState(null)
    try {
      window.localStorage.removeItem(STORAGE_KEY)
    } catch {
      // Ignore storage failures.
    }
  }, [])

  return (
    <ActiveUserContext.Provider value={{ activeUserId, setActiveUserId, clearActiveUser }}>
      {children}
    </ActiveUserContext.Provider>
  )
}

export default ActiveUserProvider
