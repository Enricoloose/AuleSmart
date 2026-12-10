import { useSuspenseQueries } from '@tanstack/react-query'
import { useMemo } from 'react'
import { reservationsApi } from '~features/reservations/api/reservationsApi'
import { usersApi } from '~features/users/api/usersApi'
import type { Lesson, Reservation, Room, User } from '~types/api'
import { lessonsApi } from '../api/lessonsApi'
import { roomsApi } from '../api/roomsApi'

export interface ScheduleCatalog {
  users: User[]
  rooms: Room[]
  lessons: Lesson[]
  reservations: Reservation[]
  userById: Map<number, User>
  roomById: Map<number, Room>
  lessonById: Map<number, Lesson>
  reservationsByLessonId: Map<number, Reservation[]>
}

export function useScheduleCatalog(): ScheduleCatalog {
  const [usersQuery, roomsQuery, lessonsQuery, reservationsQuery] = useSuspenseQueries({
    queries: [
      { queryKey: ['users'], queryFn: () => usersApi.listAll() },
      { queryKey: ['rooms'], queryFn: () => roomsApi.list() },
      { queryKey: ['lessons'], queryFn: () => lessonsApi.list() },
      { queryKey: ['reservations'], queryFn: () => reservationsApi.list() },
    ],
  })

  const users = usersQuery.data
  const rooms = roomsQuery.data
  const lessons = lessonsQuery.data
  const reservations = reservationsQuery.data

  return useMemo(() => {
    const userById = new Map<number, User>()
    for (const user of users) {
      userById.set(user.id, user)
    }

    const roomById = new Map<number, Room>()
    for (const room of rooms) {
      roomById.set(room.id, room)
    }

    const lessonById = new Map<number, Lesson>()
    for (const lesson of lessons) {
      lessonById.set(lesson.id, lesson)
    }

    const reservationsByLessonId = new Map<number, Reservation[]>()
    for (const reservation of reservations) {
      const existing = reservationsByLessonId.get(reservation.lesson_id)
      if (existing) {
        existing.push(reservation)
      } else {
        reservationsByLessonId.set(reservation.lesson_id, [reservation])
      }
    }

    return {
      users,
      rooms,
      lessons,
      reservations,
      userById,
      roomById,
      lessonById,
      reservationsByLessonId,
    }
  }, [users, rooms, lessons, reservations])
}
