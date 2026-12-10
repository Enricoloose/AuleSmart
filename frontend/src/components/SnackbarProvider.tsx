import React, { useCallback, useState } from 'react'
import { SnackbarContext, type SnackbarSeverity } from './useSnackbar'

interface SnackbarItem {
  id: number
  message: string
  severity: SnackbarSeverity
}

export const SnackbarProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [items, setItems] = useState<SnackbarItem[]>([])

  const dismiss = useCallback((id: number) => {
    setItems((prev) => prev.filter((item) => item.id !== id))
  }, [])

  const showSnackbar = useCallback(
    (message: string, severity: SnackbarSeverity = 'info') => {
      const id = Date.now() + Math.floor(Math.random() * 1000)
      setItems((prev) => [...prev, { id, message, severity }])
      window.setTimeout(() => {
        dismiss(id)
      }, 4500)
    },
    [dismiss],
  )

  return (
    <SnackbarContext.Provider value={{ showSnackbar }}>
      {children}
      <div className="snackbar-stack" role="status" aria-live="polite">
        {items.map((item) => (
          <div key={item.id} className={`snackbar snackbar--${item.severity}`}>
            <span>{item.message}</span>
            <button
              type="button"
              className="snackbar__close"
              onClick={() => dismiss(item.id)}
              aria-label="Chiudi notifica"
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </SnackbarContext.Provider>
  )
}

export default SnackbarProvider
