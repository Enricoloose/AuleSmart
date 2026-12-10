import { useNavigate } from '@tanstack/react-router'
import React, { useCallback, useMemo } from 'react'
import { useActiveUser } from '../context/useActiveUser'
import { useActiveUserRecord } from '../hooks/useUsers'
import type { User } from '~types/api'

export const UserSelectionPage: React.FC = () => {
  const { users, activeUser } = useActiveUserRecord()
  const { setActiveUserId } = useActiveUser()
  const navigate = useNavigate()

  const { students, teachers } = useMemo(() => {
    const sorted = [...users].sort((a, b) =>
      `${a.surname} ${a.name}`.localeCompare(`${b.surname} ${b.name}`, 'it'),
    )
    return {
      students: sorted.filter((u) => u.role === 'STUDENT'),
      teachers: sorted.filter((u) => u.role === 'TEACHER'),
    }
  }, [users])

  const handleSelectUser = useCallback(
    (user: User) => {
      setActiveUserId(user.id)
      void navigate({ to: user.role === 'TEACHER' ? '/docente' : '/studente' })
    },
    [setActiveUserId, navigate],
  )

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1 className="page-title">Portale prenotazione lezioni</h1>
          <p className="page-subtitle">
            Seleziona un profilo studente o docente registrato nel sistema per accedere ai servizi.
          </p>
        </div>
        {activeUser && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() =>
              void navigate({ to: activeUser.role === 'TEACHER' ? '/docente' : '/studente' })
            }
          >
            Continua come {activeUser.name} {activeUser.surname}
          </button>
        )}
      </header>

      {users.length === 0 ? (
        <section className="empty-panel">
          <h2 className="empty-panel__title">Nessun utente disponibile</h2>
          <p className="empty-panel__text">
            Il database non contiene ancora profili studente o docente. Verifica che il backend sia
            inizializzato con gli utenti di prova.
          </p>
        </section>
      ) : (
        <div className="role-columns">
          <section className="role-column" aria-labelledby="students-heading">
            <div className="section-head">
              <h2 id="students-heading" className="section-title">
                Studenti
              </h2>
              <span className="tabular-count">{students.length}</span>
            </div>
            {students.length === 0 ? (
              <p className="muted-note">Nessuno studente registrato.</p>
            ) : (
              <ul className="user-list">
                {students.map((student) => (
                  <li key={student.id} className="user-list__item">
                    <div className="user-list__meta">
                      <span className="user-list__name">
                        {student.surname} {student.name}
                      </span>
                      <span className="user-list__email">{student.email}</span>
                    </div>
                    <button
                      type="button"
                      className="btn btn--secondary"
                      onClick={() => handleSelectUser(student)}
                    >
                      Accedi
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="role-column" aria-labelledby="teachers-heading">
            <div className="section-head">
              <h2 id="teachers-heading" className="section-title">
                Docenti
              </h2>
              <span className="tabular-count">{teachers.length}</span>
            </div>
            {teachers.length === 0 ? (
              <p className="muted-note">Nessun docente registrato.</p>
            ) : (
              <ul className="user-list">
                {teachers.map((teacher) => (
                  <li key={teacher.id} className="user-list__item">
                    <div className="user-list__meta">
                      <span className="user-list__name">
                        {teacher.surname} {teacher.name}
                      </span>
                      <span className="user-list__email">{teacher.email}</span>
                    </div>
                    <button
                      type="button"
                      className="btn btn--primary"
                      onClick={() => handleSelectUser(teacher)}
                    >
                      Accedi
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      )}
    </div>
  )
}

export default UserSelectionPage
