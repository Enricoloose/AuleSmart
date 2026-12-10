import { Link } from '@tanstack/react-router'
import React, { Suspense } from 'react'
import { useActiveUser } from '~features/users/context/useActiveUser'
import { useActiveUserRecord } from '~features/users/hooks/useUsers'
import ErrorBoundary from './ErrorBoundary'

const ActiveUserControls: React.FC = () => {
  const { activeUser } = useActiveUserRecord()
  const { clearActiveUser } = useActiveUser()

  if (!activeUser) {
    return (
      <div className="portal-nav__user">
        <Link to="/" className="portal-nav__switch">
          Seleziona profilo
        </Link>
      </div>
    )
  }

  const roleLabel = activeUser.role === 'TEACHER' ? 'Docente' : 'Studente'

  return (
    <div className="portal-nav__user">
      <div className="portal-nav__identity">
        <span className="portal-nav__role">{roleLabel}</span>
        <span className="portal-nav__name">
          {activeUser.name} {activeUser.surname}
        </span>
      </div>
      <Link to="/" className="portal-nav__switch" onClick={clearActiveUser}>
        Cambia utente
      </Link>
    </div>
  )
}

const NavLinksForUser: React.FC = () => {
  const { activeUser } = useActiveUserRecord()

  if (!activeUser) {
    return (
      <Link to="/" className="portal-nav__link" activeProps={{ className: 'portal-nav__link is-active' }}>
        Accesso
      </Link>
    )
  }

  if (activeUser.role === 'STUDENT') {
    return (
      <>
        <Link
          to="/studente"
          className="portal-nav__link"
          activeProps={{ className: 'portal-nav__link is-active' }}
        >
          Lezioni attive
        </Link>
        <Link
          to="/studente/storico"
          className="portal-nav__link"
          activeProps={{ className: 'portal-nav__link is-active' }}
        >
          Storico iscrizioni
        </Link>
      </>
    )
  }

  return (
    <>
      <Link
        to="/docente"
        className="portal-nav__link"
        activeProps={{ className: 'portal-nav__link is-active' }}
      >
        Gestione lezioni
      </Link>
      <Link
        to="/docente/aule"
        className="portal-nav__link"
        activeProps={{ className: 'portal-nav__link is-active' }}
      >
        Programmazione aule
      </Link>
    </>
  )
}

export const PortalNavBar: React.FC = () => {
  return (
    <nav className="portal-nav" aria-label="Navigazione AuleSmart">
      <div className="portal-nav__inner">
        <div className="portal-nav__left">
          <Link to="/" className="portal-nav__brand">
            AuleSmart
          </Link>
          <div className="portal-nav__links">
            <ErrorBoundary fallback={null}>
              <Suspense fallback={<span className="portal-nav__placeholder" />}>
                <NavLinksForUser />
              </Suspense>
            </ErrorBoundary>
          </div>
        </div>
        <ErrorBoundary
          fallback={
            <div className="portal-nav__user">
              <Link to="/" className="portal-nav__switch">
                Accesso
              </Link>
            </div>
          }
        >
          <Suspense fallback={<span className="portal-nav__placeholder" />}>
            <ActiveUserControls />
          </Suspense>
        </ErrorBoundary>
      </div>
    </nav>
  )
}

export default PortalNavBar
