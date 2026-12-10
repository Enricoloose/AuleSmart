import { useMutation, useQueryClient } from '@tanstack/react-query'
import React, { useCallback, useMemo, useState } from 'react'
import { ApiError } from '@/lib/apiClient'
import {
  formatDurationLabel,
  getDurationMinutes,
  hasTimeOverlap,
  todayDateInputValue,
  toNaiveIsoDateTime,
  validateLessonWindow,
} from '@/lib/dateUtils'
import { useSnackbar } from '~components/useSnackbar'
import type { Lesson, Room } from '~types/api'
import { lessonsApi } from '../api/lessonsApi'

interface LessonCreateFormProps {
  teacherId: number
  rooms: Room[]
  existingLessons: Lesson[]
  initialRoomId?: number
  initialDate?: string
}

export const LessonCreateForm: React.FC<LessonCreateFormProps> = ({
  teacherId,
  rooms,
  existingLessons,
  initialRoomId,
  initialDate,
}) => {
  const queryClient = useQueryClient()
  const { showSnackbar } = useSnackbar()

  const [name, setName] = useState('')
  const [roomId, setRoomId] = useState<string>(() =>
    initialRoomId ? String(initialRoomId) : rooms[0] ? String(rooms[0].id) : '',
  )
  const [date, setDate] = useState(() => initialDate ?? todayDateInputValue())
  const [startTime, setStartTime] = useState('09:00')
  const [endTime, setEndTime] = useState('11:00')

  const startIso = useMemo(() => toNaiveIsoDateTime(date, startTime), [date, startTime])
  const endIso = useMemo(() => toNaiveIsoDateTime(date, endTime), [date, endTime])
  const durationMinutes = useMemo(() => getDurationMinutes(startIso, endIso), [startIso, endIso])

  const windowError = useMemo(() => validateLessonWindow(startIso, endIso), [startIso, endIso])

  const conflictWarning = useMemo(() => {
    const parsedRoomId = Number.parseInt(roomId, 10)
    if (!Number.isFinite(parsedRoomId) || windowError !== null) return null

    for (const lesson of existingLessons) {
      if (!hasTimeOverlap(startIso, endIso, lesson.start_time, lesson.end_time)) continue
      if (lesson.room_id === parsedRoomId) {
        return `L'aula selezionata è già occupata da "${lesson.name}" in questa fascia oraria.`
      }
      if (lesson.teacher_id === teacherId) {
        return `Hai già una lezione programmata ("${lesson.name}") in questa fascia oraria.`
      }
    }
    return null
  }, [roomId, windowError, existingLessons, startIso, endIso, teacherId])

  const createMutation = useMutation({
    mutationFn: () => {
      const parsedRoomId = Number.parseInt(roomId, 10)
      return lessonsApi.create({
        name: name.trim(),
        start_time: startIso,
        end_time: endIso,
        teacher_id: teacherId,
        room_id: parsedRoomId,
      })
    },
    onSuccess: (created) => {
      void queryClient.invalidateQueries({ queryKey: ['lessons'] })
      setName('')
      showSnackbar(`Lezione "${created.name}" prenotata con successo.`, 'success')
    },
    onError: (error: Error) => {
      const message = error instanceof ApiError ? error.detail : error.message
      showSnackbar(message, 'error')
    },
  })

  const handleSubmit = useCallback(
    (event: React.FormEvent<HTMLFormElement>) => {
      event.preventDefault()
      if (!name.trim()) {
        showSnackbar('Inserisci il nome del corso.', 'error')
        return
      }
      if (!roomId) {
        showSnackbar("Seleziona un'aula.", 'error')
        return
      }
      if (windowError) {
        showSnackbar(windowError, 'error')
        return
      }
      createMutation.mutate()
    },
    [name, roomId, windowError, createMutation, showSnackbar],
  )

  return (
    <form className="booking-form" onSubmit={handleSubmit} noValidate>
      <div className="booking-form__grid">
        <label className="field field--wide">
          <span className="field__label">Nome corso / lezione</span>
          <input
            type="text"
            className="field__input"
            maxLength={255}
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Es. Ingegneria del Software — Modulo A"
          />
        </label>

        <label className="field">
          <span className="field__label">Aula</span>
          <select
            className="field__input"
            value={roomId}
            onChange={(e) => setRoomId(e.target.value)}
            required
          >
            {rooms.length === 0 && <option value="">Nessuna aula disponibile</option>}
            {rooms.map((room) => (
              <option key={room.id} value={room.id}>
                {room.name} ({room.capacity} posti)
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span className="field__label">Data</span>
          <input
            type="date"
            className="field__input"
            value={date}
            min={todayDateInputValue()}
            onChange={(e) => setDate(e.target.value)}
            required
          />
        </label>

        <label className="field">
          <span className="field__label">Ora inizio</span>
          <input
            type="time"
            className="field__input"
            value={startTime}
            onChange={(e) => setStartTime(e.target.value)}
            required
          />
        </label>

        <label className="field">
          <span className="field__label">Ora fine</span>
          <input
            type="time"
            className="field__input"
            value={endTime}
            onChange={(e) => setEndTime(e.target.value)}
            required
          />
        </label>
      </div>

      <div className="booking-form__footer">
        <div className="booking-form__hints">
          <span className="tabular-num">
            Durata calcolata: <strong>{formatDurationLabel(durationMinutes)}</strong> (min 1h, max 2h
            30m)
          </span>
          {windowError && <span className="form-feedback is-error">{windowError}</span>}
          {!windowError && conflictWarning && (
            <span className="form-feedback is-warning">{conflictWarning}</span>
          )}
        </div>

        <button
          type="submit"
          className="btn btn--primary"
          disabled={createMutation.isPending || rooms.length === 0 || windowError !== null}
        >
          {createMutation.isPending ? 'Prenotazione...' : 'Prenota aula'}
        </button>
      </div>
    </form>
  )
}

export default LessonCreateForm
