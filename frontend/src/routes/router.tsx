import {
  createRootRoute,
  createRoute,
  createRouter,
  Outlet,
} from '@tanstack/react-router'
import AppShell from '~components/AppShell'
import {
  LazyRoomSchedulePage,
  LazyStudentHistoryPage,
  LazyStudentLessonsPage,
  LazyTeacherDashboardPage,
  LazyUserSelectionPage,
} from './lazyPages'

const rootRoute = createRootRoute({
  component: () => (
    <AppShell>
      <Outlet />
    </AppShell>
  ),
})

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: LazyUserSelectionPage,
})

const studentLessonsRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/studente',
  component: LazyStudentLessonsPage,
})

const studentHistoryRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/studente/storico',
  component: LazyStudentHistoryPage,
})

const teacherDashboardRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/docente',
  component: LazyTeacherDashboardPage,
})

const teacherRoomsRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/docente/aule',
  component: LazyRoomSchedulePage,
})

const routeTree = rootRoute.addChildren([
  indexRoute,
  studentLessonsRoute,
  studentHistoryRoute,
  teacherDashboardRoute,
  teacherRoomsRoute,
])

export const router = createRouter({
  routeTree,
  defaultNotFoundComponent: LazyUserSelectionPage,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}
