import { createContext, useContext } from 'react'

export interface ActiveUserContextValue {
  activeUserId: number | null
  setActiveUserId: (userId: number) => void
  clearActiveUser: () => void
}

export const ActiveUserContext = createContext<ActiveUserContextValue | null>(null)

export function useActiveUser(): ActiveUserContextValue {
  const ctx = useContext(ActiveUserContext)
  if (!ctx) {
    throw new Error('useActiveUser deve essere usato dentro ActiveUserProvider')
  }
  return ctx
}
