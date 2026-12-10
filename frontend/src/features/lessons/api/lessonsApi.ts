import { apiClient } from '@/lib/apiClient'
import type { Lesson, LessonCreatePayload } from '~types/api'

export interface LessonFilters {
  teacherId?: number
  roomId?: number
}

export const lessonsApi = {
  list: (filters?: LessonFilters): Promise<Lesson[]> => {
    const params = new URLSearchParams()
    if (filters?.teacherId !== undefined) params.set('teacher_id', String(filters.teacherId))
    if (filters?.roomId !== undefined) params.set('room_id', String(filters.roomId))
    const query = params.toString()
    return apiClient.get<Lesson[]>(query ? `/lessons?${query}` : '/lessons')
  },
  getById: (lessonId: number): Promise<Lesson> => apiClient.get<Lesson>(`/lessons/${lessonId}`),
  create: (payload: LessonCreatePayload): Promise<Lesson> =>
    apiClient.post<Lesson, LessonCreatePayload>('/lessons', payload),
  delete: (lessonId: number, teacherId: number): Promise<void> =>
    apiClient.delete<void>(`/lessons/${lessonId}?teacher_id=${teacherId}`),
}
