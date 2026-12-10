import { apiClient } from '@/lib/apiClient'
import type { Room } from '~types/api'

export const roomsApi = {
  list: (): Promise<Room[]> => apiClient.get<Room[]>('/rooms'),
  getById: (roomId: number): Promise<Room> => apiClient.get<Room>(`/rooms/${roomId}`),
}
