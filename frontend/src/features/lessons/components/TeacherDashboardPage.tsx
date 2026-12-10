import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from '@tanstack/react-router'
import React, { useCallback, useMemo, useState } from 'react'
import { ApiError } from '@/lib/apiClient'
import {
  canTeacherDelete,
  formatDateLabel,
  formatDateTimeLabel,
  formatDurationLabel,
  formatTimeRange,
  getDurationMinutes,
  isWithinThirtyMinutes,
  parseLocalDateTime,
} from '@/lib/dateUtils'
import { useNowMs } from '@/lib/useNowMs'
import { useSnackbar } from '~components/useSnackbar'
import { useActiveUserRecord } from '~features/users/hooks/useUsers'
import { lessonsApi } from '../api/lessonsApi'
import { useScheduleCatalog } from '../hooks/useScheduleCatalog'
import LessonCapacityMeter from './LessonCapacityMeter'
import LessonCreateForm from './LessonCreateForm'

export const TeacherDashboardPage: React.FC = () => {
  const { activeUser } = useActiveUserRecord()
  const { lessons, rooms, roomById, userById, reservationsByLessonId } = useScheduleCatalog()
  const queryClient = useQueryClient()
  const { showSnackbar } = useSnackbar()
  const nowMs = useNowMs()

  const [expandedLessonId, setExpandedLessonId] = useState<number | null>(null)
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null)

  const deleteMutation = useMutation({
    mutationFn: (lessonId: number) => {
      if (!activeUser) {
        throw new Error('Seleziona un profilo docente.')
      }
      return lessonsApi.delete(lessonId, activeUser.id)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['lessons'] })
      void queryClient.invalidateQueries({ queryKey: ['reservations'] })
      setConfirmDeleteId(null)
      showSnackbar('Lezione eliminata.', 'info')
    },
    onError: (error: Error) => {
      const message = error instanceof ApiError ? error.detail : error.message
      showSnackbar(message, 'error')
    },
  })

  const { upcomingLessons, pastLessons } = useMemo(() => {
    if (!activeUser) return { upcomingLessons: [], pastLessons: [] }
    const own = lessons.filter((l) => l.teacher_id === activeUser.id)
    return {
      upcomingLessons: own.filter((l) => parseLocalDateTime(l.end_time).getTime() > nowMs),
      pastLessons: own
        .filter((l) => parseLocalDateTime(l.end_time).getTime() <= nowMs)
        .sort(
          (a, b) =>
            parseLocalDateTime(b.start_time).getTime() -
            parseLocalDateTime(a.start_time).getTime(),
        ),
    }
  }, [lessons, activeUser, nowMs])

  const toggleStudents = useCallback((lessonId: number) => {
    setExpandedLessonId((prev) => (prev === lessonId ? null : lessonId))
  }, [])

  if (!activeUser || activeUser.role !== 'TEACHER') {
    return (
      <section className="empty-panel">
        <h1 className="empty-panel__title">Accesso area docente</h1>
        <p className="empty-panel__text">
          Per prenotare aule e gestire le lezioni seleziona un profilo docente.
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
          <h1 className="page-title">Gestione lezioni e prenotazione aule</h1>
          <p className="page-subtitle">
            Prenota un&apos;aula per il tuo corso (durata massima 2h 30m) e verifica gli studenti
            iscritti.
          </p>
        </div>
        <Link to="/docente/aule" className="btn btn--outline">
          Programmazione aule
        </Link>
      </header>

      <section className="section-block" aria-labelledby="create-lesson-title">
        <div className="section-head">
          <h2 id="create-lesson-title" className="section-title">
            Prenota aula per un corso
          </h2>
        </div>
        <LessonCreateForm
          teacherId={activeUser.id}
          rooms={rooms}
          existingLessons={lessons}
        />
      </section>

      <section className="section-block" aria-labelledby="teacher-lessons-title">
        <div className="section-head">
          <h2 id="teacher-lessons-title" className="section-title">
            Le tue lezioni programmate
          </h2>
          <span className="tabular-count">{upcomingLessons.length}</span>
        </div>

        {upcomingLessons.length === 0 ? (
          <p className="muted-note">Non hai lezioni attive o future programmate.</p>
        ) : (
          <div className="timetable-list">
            {upcomingLessons.map((lesson) => {
              const room = roomById.get(lesson.room_id)
              const capacity = room?.capacity ?? 0
              const lessonReservations = reservationsByLessonId.get(lesson.id) ?? []
              const enrolledCount = lessonReservations.length
              const isExpanded = expandedLessonId === lesson.id
              const isConfirming = confirmDeleteId === lesson.id
              const now = new Date(nowMs)
              const deletable = canTeacherDelete(lesson.start_time, now)
              const nearStart = isWithinThirtyMinutes(lesson.start_time, now)
              const durationMinutes = getDurationMinutes(lesson.start_time, lesson.end_time)

              return (
                <article key={lesson.id} className="timetable-row-group">
                  <div className="timetable-row">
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
                        <h3 className="timetable-row__title">{lesson.name}</h3>
                        {!deletable && <span className="status-tag is-muted">In corso</span>}
                        {deletable && nearStart && (
                          <span className="status-tag is-warning">Entro 30 min dall&apos;inizio</span>
                        )}
                      </div>
                      <dl className="meta-inline">
                        <div>
                          <dt>Aula</dt>
                          <dd>{room ? room.name : `Aula #${lesson.room_id}`}</dd>
                        </div>
                        <div>
                          <dt>Iscritti</dt>
                          <dd className="tabular-num">
                            {enrolledCount} / {capacity}
                          </dd>
                        </div>
                      </dl>
                      <LessonCapacityMeter enrolledCount={enrolledCount} capacity={capacity} />
                    </div>

                    <div className="timetable-row__actions">
                      <button
                        type="button"
                        className="btn btn--secondary"
                        onClick={() => toggleStudents(lesson.id)}
                        aria-expanded={isExpanded}
                      >
                        {isExpanded ? 'Nascondi iscritti' : `Studenti iscritti (${enrolledCount})`}
                      </button>

                      {deletable &&
                        (isConfirming ? (
                          <div className="confirm-group">
                            <button
                              type="button"
                              className="btn btn--danger"
                              disabled={deleteMutation.isPending}
                              onClick={() => deleteMutation.mutate(lesson.id)}
                            >
                              Conferma
                            </button>
                            <button
                              type="button"
                              className="btn btn--ghost"
                              onClick={() => setConfirmDeleteId(null)}
                            >
                              Annulla
                            </button>
                          </div>
                        ) : (
                          <button
                            type="button"
                            className="btn btn--danger-outline"
                            onClick={() => setConfirmDeleteId(lesson.id)}
                          >
                            Elimina lezione
                          </button>
                        ))}
                    </div>
                  </div>

                  {isExpanded && (
                    <div className="enrolled-panel">
                      <h4 className="enrolled-panel__title">
                        Elenco studenti iscritti ({enrolledCount})
                      </h4>
                      {lessonReservations.length === 0 ? (
                        <p className="muted-note">Nessuno studente iscritto a questa lezione.</p>
                      ) : (
                        <div className="table-wrap">
                          <table className="data-table">
                            <thead>
                              <tr>
                                <th>Studente</th>
                                <th>Email</th>
                                <th>Iscritto il</th>
                              </tr>
                            </thead>
                            <tbody>
                              {lessonReservations.map((res) => {
                                const student = userById.get(res.student_id)
                                return (
                                  <tr key={res.id}>
                                    <td>
                                      {student
                                        ? `${student.surname} ${student.name}`
                                        : `Studente #${res.student_id}`}
                                    </td>
                                    <td>{student?.email ?? '—'}</td>
                                    <td className="tabular-num">
                                      {formatDateTimeLabel(res.created_at)}
                                    </td>
                                  </tr>
                                )
                              })}
                            </tbody>
                          </table>
                        </div>
                      )}
                    </div>
                  )}
                </article>
              )
            })}
          </div>
        )}
      </section>

      {pastLessons.length > 0 && (
        <section className="section-block" aria-labelledby="past-teacher-lessons">
          <div className="section-head">
            <h2 id="past-teacher-lessons" className="section-title">
              Lezioni concluse
            </h2>
            <span className="tabular-count">{pastLessons.length}</span>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Corso</th>
                  <th>Data</th>
                  <th>Orario</th>
                  <th>Aula</th>
                  <th>Iscritti</th>
                </tr>
              </thead>
              <tbody>
                {pastLessons.map((lesson) => {
                  const room = roomById.get(lesson.room_id)
                  const count = reservationsByLessonId.get(lesson.id)?.length ?? 0
                  return (
                    <tr key={lesson.id}>
                      <td>{lesson.name}</td>
                      <td className="tabular-num">{formatDateLabel(lesson.start_time)}</td>
                      <td className="tabular-num">
                        {formatTimeRange(lesson.start_time, lesson.end_time)}
                      </td>
                      <td>{room ? room.name : `Aula #${lesson.room_id}`}</td>
                      <td className="tabular-num">
                        {count} / {room?.capacity ?? 0}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}

export default TeacherDashboardPage
