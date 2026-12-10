import { apiClient } from '@/lib/apiClient'
import type { User } from '~types/api'

export const usersApi = {
  listAll: (): Promise<User[]> => apiClient.get<User[]>('/users'),
  listStudents: (): Promise<User[]> => apiClient.get<User[]>('/users/students'),
  listTeachers: (): Promise<User[]> => apiClient.get<User[]>('/users/teachers'),
  getById: (userId: number): Promise<User> => apiClient.get<User>(`/users/${userId}`),
}
