import { QueryClientProvider } from '@tanstack/react-query'
import { RouterProvider } from '@tanstack/react-router'
import React from 'react'
import { queryClient } from '@/lib/queryClient'
import { router } from '@/routes/router'
import SnackbarProvider from '~components/SnackbarProvider'
import { ActiveUserProvider } from '~features/users/context/ActiveUserContext'
import './App.css'

export const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <ActiveUserProvider>
        <SnackbarProvider>
          <RouterProvider router={router} />
        </SnackbarProvider>
      </ActiveUserProvider>
    </QueryClientProvider>
  )
}

export default App
