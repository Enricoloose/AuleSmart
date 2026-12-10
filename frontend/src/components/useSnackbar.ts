import { createContext, useContext } from 'react'

export type SnackbarSeverity = 'success' | 'error' | 'info'

export interface SnackbarContextValue {
  showSnackbar: (message: string, severity?: SnackbarSeverity) => void
}

export const SnackbarContext = createContext<SnackbarContextValue | null>(null)

export function useSnackbar(): SnackbarContextValue {
  const ctx = useContext(SnackbarContext)
  if (!ctx) {
    throw new Error('useSnackbar deve essere usato dentro SnackbarProvider')
  }
  return ctx
}
