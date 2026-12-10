import { QueryErrorResetBoundary } from '@tanstack/react-query'
import React from 'react'
import ErrorBoundary from './ErrorBoundary'
import Footer from './footer'
import Header from './header'
import PortalNavBar from './PortalNavBar'

interface AppShellProps {
  children: React.ReactNode
}

export const AppShell: React.FC<AppShellProps> = ({ children }) => {
  return (
    <>
      <Header />
      <PortalNavBar />
      <main className="app-main">
        <QueryErrorResetBoundary>
          {({ reset }) => <ErrorBoundary onReset={reset}>{children}</ErrorBoundary>}
        </QueryErrorResetBoundary>
      </main>
      <Footer />
    </>
  )
}

export default AppShell
