import React, { lazy } from 'react'
import SuspenseLoader from '~components/SuspenseLoader'

const UserSelectionPage = lazy(
  () => import('~features/users/components/UserSelectionPage'),
)
const StudentLessonsPage = lazy(
  () => import('~features/lessons/components/StudentLessonsPage'),
)
const StudentHistoryPage = lazy(
  () => import('~features/reservations/components/StudentHistoryPage'),
)
const TeacherDashboardPage = lazy(
  () => import('~features/lessons/components/TeacherDashboardPage'),
)
const RoomSchedulePage = lazy(
  () => import('~features/lessons/components/RoomSchedulePage'),
)

export const LazyUserSelectionPage: React.FC = () => (
  <SuspenseLoader rows={4}>
    <UserSelectionPage />
  </SuspenseLoader>
)

export const LazyStudentLessonsPage: React.FC = () => (
  <SuspenseLoader rows={5}>
    <StudentLessonsPage />
  </SuspenseLoader>
)

export const LazyStudentHistoryPage: React.FC = () => (
  <SuspenseLoader rows={4}>
    <StudentHistoryPage />
  </SuspenseLoader>
)

export const LazyTeacherDashboardPage: React.FC = () => (
  <SuspenseLoader rows={5}>
    <TeacherDashboardPage />
  </SuspenseLoader>
)

export const LazyRoomSchedulePage: React.FC = () => (
  <SuspenseLoader rows={4}>
    <RoomSchedulePage />
  </SuspenseLoader>
)
