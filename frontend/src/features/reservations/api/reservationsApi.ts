import { apiClient } from '@/lib/apiClient'
import type { Reservation, ReservationCreatePayload } from '~types/api'

export interface ReservationFilters {
  studentId?: number
  lessonId?: number
}

export const reservationsApi = {
  list: (filters?: ReservationFilters): Promise<Reservation[]> => {
    const params = new URLSearchParams()
    if (filters?.studentId !== undefined) params.set('student_id', String(filters.studentId))
    if (filters?.lessonId !== undefined) params.set('lesson_id', String(filters.lessonId))
    const query = params.toString()
    return apiClient.get<Reservation[]>(query ? `/reservations?${query}` : '/reservations')
  },
  getById: (reservationId: number): Promise<Reservation> =>
    apiClient.get<Reservation>(`/reservations/${reservationId}`),
  create: (payload: ReservationCreatePayload): Promise<Reservation> =>
    apiClient.post<Reservation, ReservationCreatePayload>('/reservations', payload),
  delete: (reservationId: number, studentId: number): Promise<void> =>
    apiClient.delete<void>(`/reservations/${reservationId}?student_id=${studentId}`),
}
