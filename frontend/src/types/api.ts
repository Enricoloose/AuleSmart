export type UserRole = 'STUDENT' | 'TEACHER'

export interface User {
  id: number
  email: string
  name: string
  surname: string
  role: UserRole
}

export interface Room {
  id: number
  name: string
  capacity: number
}

export interface Lesson {
  id: number
  name: string
  start_time: string
  end_time: string
  teacher_id: number
  room_id: number
}

export interface LessonCreatePayload {
  name: string
  start_time: string
  end_time: string
  teacher_id: number
  room_id: number
}

export interface Reservation {
  id: number
  student_id: number
  lesson_id: number
  created_at: string
}

export interface ReservationCreatePayload {
  student_id: number
  lesson_id: number
}
