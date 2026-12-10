import { useSuspenseQuery } from '@tanstack/react-query'
import { useMemo } from 'react'
import type { User } from '~types/api'
import { usersApi } from '../api/usersApi'
import { useActiveUser } from '../context/useActiveUser'

export function useAllUsers() {
  return useSuspenseQuery({
    queryKey: ['users'],
    queryFn: () => usersApi.listAll(),
  })
}

export function useActiveUserRecord(): {
  activeUser: User | null
  users: User[]
} {
  const { data: users } = useAllUsers()
  const { activeUserId } = useActiveUser()

  const activeUser = useMemo(() => {
    if (activeUserId === null) return null
    return users.find((u) => u.id === activeUserId) ?? null
  }, [users, activeUserId])

  return { activeUser, users }
}
