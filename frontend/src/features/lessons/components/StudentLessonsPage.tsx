import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from '@tanstack/react-router'
import React, { useCallback, useMemo, useState } from 'react'
import { ApiError } from '@/lib/apiClient'
import {
  canStudentCancel,
  formatDateLabel,
  formatDurationLabel,
  formatTimeRange,
  getDurationMinutes,
  hasTimeOverlap,
  parseLocalDateTime,
  toLocalDateKey,
} from '@/lib/dateUtils'
import { useNowMs } from '@/lib/useNowMs'
import { useSnackbar } from '~components/useSnackbar'
import { reservationsApi } from '~features/reservations/api/reservationsApi'
import { useActiveUserRecord } from '~features/users/hooks/useUsers'
import type { Lesson, Reservation } from '~types/api'
import { useScheduleCatalog } from '../hooks/useScheduleCatalog'
import LessonCapacityMeter from './LessonCapacityMeter'

export const StudentLessonsPage: React.FC = () => {
  const { activeUser } = useActiveUserRecord()
  const { lessons, userById, roomById, reservations, reservationsByLessonId } =
    useScheduleCatalog()
  const queryClient = useQueryClient()
  const { showSnackbar } = useSnackbar()
  const nowMs = useNowMs()

  const [searchQuery, setSearchQuery] = useState('')
  const [dateFilter, setDateFilter] = useState('')
  const [onlyAvailable, setOnlyAvailable] = useState(false)

  const bookMutation = useMutation({
    mutationFn: (lessonId: number) => {
      if (!activeUser) {
        throw new Error('Seleziona un profilo studente.')
      }
      return reservationsApi.create({ student_id: activeUser.id, lesson_id: lessonId })
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['reservations'] })
      showSnackbar('Iscrizione alla lezione confermata.', 'success')
    },
    onError: (error: Error) => {
      const message = error instanceof ApiError ? error.detail : error.message
      showSnackbar(message, 'error')
    },
  })

  const cancelMutation = useMutation({
    mutationFn: (reservationId: number) => {
      if (!activeUser) {
        throw new Error('Seleziona un profilo studente.')
      }
      return reservationsApi.delete(reservationId, activeUser.id)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['reservations'] })
      showSnackbar('Prenotazione cancellata.', 'info')
    },
    onError: (error: Error) => {
      const message = error instanceof ApiError ? error.detail : error.message
      showSnackbar(message, 'error')
    },
  })

  const studentReservationByLessonId = useMemo(() => {
    const map = new Map<number, Reservation>()
    if (!activeUser) return map
    for (const res of reservations) {
      if (res.student_id === activeUser.id) {
        map.set(res.lesson_id, res)
      }
    }
    return map
  }, [reservations, activeUser])

  const studentBookedLessons = useMemo(() => {
    const booked: Lesson[] = []
    for (const lesson of lessons) {
      if (studentReservationByLessonId.has(lesson.id)) {
        booked.push(lesson)
      }
    }
    return booked
  }, [lessons, studentReservationByLessonId])

  const activeLessons = useMemo(() => {
    const normalizedSearch = searchQuery.trim().toLowerCase()

    return lessons.filter((lesson) => {
      if (parseLocalDateTime(lesson.end_time).getTime() <= nowMs) {
        return false
      }
      if (dateFilter && toLocalDateKey(lesson.start_time) !== dateFilter) {
        return false
      }
      const room = roomById.get(lesson.room_id)
      const teacher = userById.get(lesson.teacher_id)
      const enrolledCount = reservationsByLessonId.get(lesson.id)?.length ?? 0
      const remaining = (room?.capacity ?? 0) - enrolledCount

      if (onlyAvailable && remaining <= 0) {
        return false
      }

      if (normalizedSearch.length > 0) {
        const teacherName = teacher ? `${teacher.name} ${teacher.surname}`.toLowerCase() : ''
        const roomName = room?.name.toLowerCase() ?? ''
        const matches =
          lesson.name.toLowerCase().includes(normalizedSearch) ||
          teacherName.includes(normalizedSearch) ||
          roomName.includes(normalizedSearch)
        if (!matches) return false
      }

      return true
    })
  }, [lessons, nowMs, dateFilter, onlyAvailable, searchQuery, roomById, userById, reservationsByLessonId])

  const handleBook = useCallback(
    (lessonId: number) => {
      bookMutation.mutate(lessonId)
    },
    [bookMutation],
  )

  const handleCancel = useCallback(
    (reservationId: number) => {
      cancelMutation.mutate(reservationId)
    },
    [cancelMutation],
  )

  if (!activeUser || activeUser.role !== 'STUDENT') {
    return (
      <section className="empty-panel">
        <h1 className="empty-panel__title">Accesso area studente</h1>
        <p className="empty-panel__text">
          Per visualizzare e prenotare le lezioni attive seleziona un profilo studente.
        </p>
        <Link to="/" className="btn btn--primary">
          Seleziona profilo
        </Link>
      </section>
    )
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1 className="page-title">Lezioni attive</h1>
          <p className="page-subtitle">
            Consulta orari, aule e posti residui per prenotare la presenza in aula.
          </p>
        </div>
        <Link to="/studente/storico" className="btn btn--outline">
          Storico iscrizioni ({studentReservationByLessonId.size})
        </Link>
      </header>

      <section className="filter-bar" aria-label="Filtra lezioni">
        <label className="field">
          <span className="field__label">Cerca corso, docente o aula</span>
          <input
            type="search"
            className="field__input"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Es. Algoritmi, Aula 5..."
          />
        </label>

        <label className="field">
          <span className="field__label">Data</span>
          <input
            type="date"
            className="field__input"
            value={dateFilter}
            onChange={(e) => setDateFilter(e.target.value)}
          />
        </label>

        <label className="checkbox-field">
          <input
            type="checkbox"
            checked={onlyAvailable}
            onChange={(e) => setOnlyAvailable(e.target.checked)}
          />
          <span>Solo con posti disponibili</span>
        </label>

        {(searchQuery || dateFilter || onlyAvailable) && (
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => {
              setSearchQuery('')
              setDateFilter('')
              setOnlyAvailable(false)
            }}
          >
            Reimposta filtri
          </button>
        )}
      </section>

      {activeLessons.length === 0 ? (
        <section className="empty-panel">
          <h2 className="empty-panel__title">Nessuna lezione attiva trovata</h2>
          <p className="empty-panel__text">
            Non ci sono lezioni programmate corrispondenti ai criteri selezionati.
          </p>
        </section>
      ) : (
        <div className="timetable-list" role="list">
          {activeLessons.map((lesson) => {
            const room = roomById.get(lesson.room_id)
            const teacher = userById.get(lesson.teacher_id)
            const enrolledCount = reservationsByLessonId.get(lesson.id)?.length ?? 0
            const capacity = room?.capacity ?? 0
            const remaining = Math.max(0, capacity - enrolledCount)
            const existingReservation = studentReservationByLessonId.get(lesson.id)
            const now = new Date(nowMs)
            const hasStarted = parseLocalDateTime(lesson.start_time).getTime() <= nowMs
            const overlapsExisting =
              !existingReservation &&
              studentBookedLessons.some(
                (booked) =>
                  booked.id !== lesson.id &&
                  hasTimeOverlap(
                    lesson.start_time,
                    lesson.end_time,
                    booked.start_time,
                    booked.end_time,
                  ),
              )
            const durationMinutes = getDurationMinutes(lesson.start_time, lesson.end_time)
            const cancellable = existingReservation
              ? canStudentCancel(lesson.start_time, now)
              : false
            const isBusy = bookMutation.isPending || cancelMutation.isPending

            return (
              <article key={lesson.id} className="timetable-row" role="listitem">
                <div className="timetable-row__time">
                  <span className="timetable-row__clock">
                    {formatTimeRange(lesson.start_time, lesson.end_time)}
                  </span>
                  <span className="timetable-row__date">{formatDateLabel(lesson.start_time)}</span>
                  <span className="timetable-row__duration">
                    {formatDurationLabel(durationMinutes)}
                  </span>
                </div>

                <div className="timetable-row__details">
                  <div className="timetable-row__headline">
                    <h2 className="timetable-row__title">{lesson.name}</h2>
                    {existingReservation && <span className="status-tag is-booked">Iscritto</span>}
                    {!existingReservation && hasStarted && (
                      <span className="status-tag is-muted">In corso</span>
                    )}
                    {!existingReservation && !hasStarted && remaining === 0 && (
                      <span className="status-tag is-full">Completa</span>
                    )}
                  </div>
                  <dl className="meta-inline">
                    <div>
                      <dt>Aula</dt>
                      <dd>{room ? room.name : `Aula #${lesson.room_id}`}</dd>
                    </div>
                    <div>
                      <dt>Docente</dt>
                      <dd>
                        {teacher ? `${teacher.name} ${teacher.surname}` : `Docente #${lesson.teacher_id}`}
                      </dd>
                    </div>
                    <div>
                      <dt>Capienza totale</dt>
                      <dd className="tabular-num">{capacity} posti</dd>
                    </div>
                  </dl>
                  <LessonCapacityMeter enrolledCount={enrolledCount} capacity={capacity} />
                </div>

                <div className="timetable-row__actions">
                  {existingReservation ? (
                    cancellable ? (
                      <button
                        type="button"
                        className="btn btn--danger-outline"
                        disabled={isBusy}
                        onClick={() => handleCancel(existingReservation.id)}
                      >
                        Cancella prenotazione
                      </button>
                    ) : (
                      <span className="action-note">
                        Cancellazione non disponibile negli ultimi 30 minuti
                      </span>
                    )
                  ) : (
                    <button
                      type="button"
                      className="btn btn--primary"
                      disabled={isBusy || hasStarted || remaining === 0 || overlapsExisting}
                      onClick={() => handleBook(lesson.id)}
                    >
                      {hasStarted
                        ? 'Lezione iniziata'
                        : remaining === 0
                          ? 'Posti esauriti'
                          : overlapsExisting
                            ? 'Orario sovrapposto'
                            : 'Iscriviti'}
                    </button>
                  )}
                </div>
              </article>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default StudentLessonsPage
