import { Link } from '@tanstack/react-router'
import React, { useMemo, useState } from 'react'
import {
  formatDateLabel,
  formatTimeRange,
  todayDateInputValue,
  toLocalDateKey,
} from '@/lib/dateUtils'
import { useActiveUserRecord } from '~features/users/hooks/useUsers'
import type { Lesson } from '~types/api'
import { useScheduleCatalog } from '../hooks/useScheduleCatalog'

export const RoomSchedulePage: React.FC = () => {
  const { activeUser } = useActiveUserRecord()
  const { rooms, lessons, userById, roomById, reservationsByLessonId } = useScheduleCatalog()

  const [selectedDate, setSelectedDate] = useState<string>(() => todayDateInputValue())
  const [selectedRoomId, setSelectedRoomId] = useState<string>('')

  const lessonsForDate = useMemo(() => {
    return lessons.filter((lesson) => toLocalDateKey(lesson.start_time) === selectedDate)
  }, [lessons, selectedDate])

  const lessonsByRoomId = useMemo(() => {
    const map = new Map<number, Lesson[]>()
    for (const lesson of lessonsForDate) {
      const list = map.get(lesson.room_id)
      if (list) {
        list.push(lesson)
      } else {
        map.set(lesson.room_id, [lesson])
      }
    }
    return map
  }, [lessonsForDate])

  const visibleRooms = useMemo(() => {
    const parsedId = Number.parseInt(selectedRoomId, 10)
    const filtered = Number.isFinite(parsedId) ? rooms.filter((r) => r.id === parsedId) : rooms
    return [...filtered].sort((a, b) => a.name.localeCompare(b.name, 'it'))
  }, [rooms, selectedRoomId])

  const filteredScheduleLessons = useMemo(() => {
    const parsedId = Number.parseInt(selectedRoomId, 10)
    if (!Number.isFinite(parsedId)) return lessonsForDate
    return lessonsForDate.filter((l) => l.room_id === parsedId)
  }, [lessonsForDate, selectedRoomId])

  if (!activeUser || activeUser.role !== 'TEACHER') {
    return (
      <section className="empty-panel">
        <h1 className="empty-panel__title">Programmazione aule</h1>
        <p className="empty-panel__text">
          Seleziona un profilo docente per visualizzare la disponibilità e la programmazione delle
          aule.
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
          <h1 className="page-title">Disponibilità e programmazione aule</h1>
          <p className="page-subtitle">
            Verifica capienza, slot occupati e corsi degli altri docenti per la data selezionata.
          </p>
        </div>
        <Link to="/docente" className="btn btn--primary">
          Prenota aula
        </Link>
      </header>

      <section className="filter-bar" aria-label="Filtra programmazione">
        <label className="field">
          <span className="field__label">Data</span>
          <input
            type="date"
            className="field__input"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
          />
        </label>

        <label className="field">
          <span className="field__label">Aula</span>
          <select
            className="field__input"
            value={selectedRoomId}
            onChange={(e) => setSelectedRoomId(e.target.value)}
          >
            <option value="">Tutte le aule ({rooms.length})</option>
            {rooms.map((room) => (
              <option key={room.id} value={room.id}>
                {room.name} ({room.capacity} posti)
              </option>
            ))}
          </select>
        </label>
      </section>

      <section className="section-block" aria-labelledby="rooms-availability-heading">
        <div className="section-head">
          <h2 id="rooms-availability-heading" className="section-title">
            Aule e slot temporali ({formatDateLabel(`${selectedDate}T00:00:00`)})
          </h2>
          <span className="tabular-count">{visibleRooms.length}</span>
        </div>

        {visibleRooms.length === 0 ? (
          <p className="muted-note">Nessuna aula registrata nel sistema.</p>
        ) : (
          <div className="room-grid">
            {visibleRooms.map((room) => {
              const occupiedSlots = lessonsByRoomId.get(room.id) ?? []
              return (
                <article key={room.id} className="room-card">
                  <div className="room-card__head">
                    <h3 className="room-card__title">{room.name}</h3>
                    <span className="room-card__capacity">{room.capacity} posti</span>
                  </div>

                  {occupiedSlots.length === 0 ? (
                    <p className="room-card__free">Libera per tutta la giornata</p>
                  ) : (
                    <ul className="room-slot-list">
                      {occupiedSlots.map((slot) => {
                        const teacher = userById.get(slot.teacher_id)
                        const isOwn = slot.teacher_id === activeUser.id
                        return (
                          <li key={slot.id} className="room-slot-list__item">
                            <span className="room-slot-list__time">
                              {formatTimeRange(slot.start_time, slot.end_time)}
                            </span>
                            <div className="room-slot-list__info">
                              <strong>{slot.name}</strong>
                              <span>
                                {teacher
                                  ? `${teacher.name} ${teacher.surname}`
                                  : `Docente #${slot.teacher_id}`}
                                {isOwn ? ' (Tu)' : ''}
                              </span>
                            </div>
                          </li>
                        )
                      })}
                    </ul>
                  )}
                </article>
              )
            })}
          </div>
        )}
      </section>

      <section className="section-block" aria-labelledby="all-courses-schedule-heading">
        <div className="section-head">
          <h2 id="all-courses-schedule-heading" className="section-title">
            Programmazione completa dei corsi del giorno
          </h2>
          <span className="tabular-count">{filteredScheduleLessons.length}</span>
        </div>

        {filteredScheduleLessons.length === 0 ? (
          <p className="muted-note">Nessun corso programmato nella data selezionata.</p>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Orario</th>
                  <th>Corso</th>
                  <th>Aula</th>
                  <th>Docente</th>
                  <th>Iscritti / Capienza</th>
                </tr>
              </thead>
              <tbody>
                {filteredScheduleLessons.map((lesson) => {
                  const room = roomById.get(lesson.room_id)
                  const teacher = userById.get(lesson.teacher_id)
                  const enrolled = reservationsByLessonId.get(lesson.id)?.length ?? 0
                  const isOwn = lesson.teacher_id === activeUser.id

                  return (
                    <tr key={lesson.id} className={isOwn ? 'is-own-row' : undefined}>
                      <td className="tabular-num">
                        {formatTimeRange(lesson.start_time, lesson.end_time)}
                      </td>
                      <td>
                        {lesson.name}
                        {isOwn && <span className="inline-badge">Tuo corso</span>}
                      </td>
                      <td>{room ? room.name : `Aula #${lesson.room_id}`}</td>
                      <td>
                        {teacher
                          ? `${teacher.name} ${teacher.surname}`
                          : `Docente #${lesson.teacher_id}`}
                      </td>
                      <td className="tabular-num">
                        {enrolled} / {room?.capacity ?? 0}
                      </td>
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

export default RoomSchedulePage
