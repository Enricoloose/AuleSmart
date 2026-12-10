import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from '@tanstack/react-router'
import React, { useCallback, useMemo } from 'react'
import { ApiError } from '@/lib/apiClient'
import {
  canStudentCancel,
  formatDateLabel,
  formatDateTimeLabel,
  formatTimeRange,
  parseLocalDateTime,
} from '@/lib/dateUtils'
import { useNowMs } from '@/lib/useNowMs'
import { useSnackbar } from '~components/useSnackbar'
import { useScheduleCatalog } from '~features/lessons/hooks/useScheduleCatalog'
import { useActiveUserRecord } from '~features/users/hooks/useUsers'
import type { Lesson, Reservation } from '~types/api'
import { reservationsApi } from '../api/reservationsApi'

interface EnrichedReservation {
  reservation: Reservation
  lesson: Lesson
}

export const StudentHistoryPage: React.FC = () => {
  const { activeUser } = useActiveUserRecord()
  const { reservations, lessonById, roomById, userById } = useScheduleCatalog()
  const queryClient = useQueryClient()
  const { showSnackbar } = useSnackbar()
  const nowMs = useNowMs()

  const cancelMutation = useMutation({
    mutationFn: (reservationId: number) => {
      if (!activeUser) {
        throw new Error('Seleziona un profilo studente.')
      }
      return reservationsApi.delete(reservationId, activeUser.id)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['reservations'] })
      showSnackbar('Prenotazione cancellata con successo.', 'info')
    },
    onError: (error: Error) => {
      const message = error instanceof ApiError ? error.detail : error.message
      showSnackbar(message, 'error')
    },
  })

  const { activeReservations, pastReservations } = useMemo(() => {
    if (!activeUser) {
      return { activeReservations: [] as EnrichedReservation[], pastReservations: [] as EnrichedReservation[] }
    }

    const active: EnrichedReservation[] = []
    const past: EnrichedReservation[] = []

    for (const reservation of reservations) {
      if (reservation.student_id !== activeUser.id) continue
      const lesson = lessonById.get(reservation.lesson_id)
      if (!lesson) continue
      if (parseLocalDateTime(lesson.end_time).getTime() > nowMs) {
        active.push({ reservation, lesson })
      } else {
        past.push({ reservation, lesson })
      }
    }

    active.sort(
      (a, b) =>
        parseLocalDateTime(a.lesson.start_time).getTime() -
        parseLocalDateTime(b.lesson.start_time).getTime(),
    )
    past.sort(
      (a, b) =>
        parseLocalDateTime(b.lesson.start_time).getTime() -
        parseLocalDateTime(a.lesson.start_time).getTime(),
    )

    return { activeReservations: active, pastReservations: past }
  }, [reservations, activeUser, lessonById, nowMs])

  const handleCancel = useCallback(
    (reservationId: number) => {
      cancelMutation.mutate(reservationId)
    },
    [cancelMutation],
  )

  if (!activeUser || activeUser.role !== 'STUDENT') {
    return (
      <section className="empty-panel">
        <h1 className="empty-panel__title">Storico iscrizioni studente</h1>
        <p className="empty-panel__text">
          Seleziona un profilo studente per consultare il riepilogo delle tue iscrizioni.
        </p>
        <Link to="/" className="btn btn--primary">
          Seleziona profilo
        </Link>
      </section>
    )
  }

  const totalCount = activeReservations.length + pastReservations.length

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1 className="page-title">Riepilogo e storico iscrizioni</h1>
          <p className="page-subtitle">
            Gestisci le prenotazioni attive e consulta lo storico delle lezioni passate.
          </p>
        </div>
        <Link to="/studente" className="btn btn--secondary">
          Torna alle lezioni attive
        </Link>
      </header>

      <section className="summary-strip" aria-label="Statistiche iscrizioni">
        <div className="summary-strip__item">
          <span className="summary-strip__value">{activeReservations.length}</span>
          <span className="summary-strip__label">Prenotazioni attive</span>
        </div>
        <div className="summary-strip__item">
          <span className="summary-strip__value">{pastReservations.length}</span>
          <span className="summary-strip__label">Lezioni passate</span>
        </div>
        <div className="summary-strip__item">
          <span className="summary-strip__value">{totalCount}</span>
          <span className="summary-strip__label">Totale iscrizioni</span>
        </div>
      </section>

      <section className="section-block" aria-labelledby="active-bookings-title">
        <div className="section-head">
          <h2 id="active-bookings-title" className="section-title">
            Prenotazioni attive
          </h2>
          <span className="tabular-count">{activeReservations.length}</span>
        </div>

        {activeReservations.length === 0 ? (
          <p className="muted-note">Nessuna prenotazione attiva al momento.</p>
        ) : (
          <div className="timetable-list">
            {activeReservations.map(({ reservation, lesson }) => {
              const room = roomById.get(lesson.room_id)
              const teacher = userById.get(lesson.teacher_id)
              const cancellable = canStudentCancel(lesson.start_time, new Date(nowMs))

              return (
                <article key={reservation.id} className="timetable-row">
                  <div className="timetable-row__time">
                    <span className="timetable-row__clock">
                      {formatTimeRange(lesson.start_time, lesson.end_time)}
                    </span>
                    <span className="timetable-row__date">{formatDateLabel(lesson.start_time)}</span>
                  </div>

                  <div className="timetable-row__details">
                    <h3 className="timetable-row__title">{lesson.name}</h3>
                    <dl className="meta-inline">
                      <div>
                        <dt>Aula</dt>
                        <dd>{room ? `${room.name} (${room.capacity} posti)` : `Aula #${lesson.room_id}`}</dd>
                      </div>
                      <div>
                        <dt>Docente</dt>
                        <dd>
                          {teacher
                            ? `${teacher.name} ${teacher.surname}`
                            : `Docente #${lesson.teacher_id}`}
                        </dd>
                      </div>
                      <div>
                        <dt>Prenotata il</dt>
                        <dd className="tabular-num">{formatDateTimeLabel(reservation.created_at)}</dd>
                      </div>
                    </dl>
                  </div>

                  <div className="timetable-row__actions">
                    {cancellable ? (
                      <button
                        type="button"
                        className="btn btn--danger-outline"
                        disabled={cancelMutation.isPending}
                        onClick={() => handleCancel(reservation.id)}
                      >
                        Cancella prenotazione
                      </button>
                    ) : (
                      <span className="action-note">
                        Cancellabile fino a 30 min prima dell&apos;inizio
                      </span>
                    )}
                  </div>
                </article>
              )
            })}
          </div>
        )}
      </section>

      <section className="section-block" aria-labelledby="past-bookings-title">
        <div className="section-head">
          <h2 id="past-bookings-title" className="section-title">
            Storico lezioni passate
          </h2>
          <span className="tabular-count">{pastReservations.length}</span>
        </div>

        {pastReservations.length === 0 ? (
          <p className="muted-note">Nessuna iscrizione passata registrata.</p>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Corso</th>
                  <th>Data</th>
                  <th>Orario</th>
                  <th>Aula</th>
                  <th>Docente</th>
                  <th>Prenotata il</th>
                </tr>
              </thead>
              <tbody>
                {pastReservations.map(({ reservation, lesson }) => {
                  const room = roomById.get(lesson.room_id)
                  const teacher = userById.get(lesson.teacher_id)
                  return (
                    <tr key={reservation.id}>
                      <td>{lesson.name}</td>
                      <td className="tabular-num">{formatDateLabel(lesson.start_time)}</td>
                      <td className="tabular-num">
                        {formatTimeRange(lesson.start_time, lesson.end_time)}
                      </td>
                      <td>{room ? room.name : `Aula #${lesson.room_id}`}</td>
                      <td>
                        {teacher
                          ? `${teacher.name} ${teacher.surname}`
                          : `Docente #${lesson.teacher_id}`}
                      </td>
                      <td className="tabular-num">{formatDateTimeLabel(reservation.created_at)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}

export default StudentHistoryPage
