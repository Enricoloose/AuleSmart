export const MIN_LESSON_MINUTES = 60
export const MAX_LESSON_MINUTES = 150
export const STUDENT_CANCEL_CUTOFF_MINUTES = 30

function pad2(value: number): string {
  return String(value).padStart(2, '0')
}

export function parseLocalDateTime(iso: string): Date {
  return new Date(iso)
}

export function toLocalDateKey(isoOrDate: string | Date): string {
  const d = typeof isoOrDate === 'string' ? parseLocalDateTime(isoOrDate) : isoOrDate
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`
}

export function todayDateInputValue(now: Date = new Date()): string {
  return toLocalDateKey(now)
}

export function toNaiveIsoDateTime(dateStr: string, timeStr: string): string {
  const normalizedTime = timeStr.length === 5 ? `${timeStr}:00` : timeStr
  return `${dateStr}T${normalizedTime}`
}

export function getDurationMinutes(startIso: string, endIso: string): number {
  const startMs = parseLocalDateTime(startIso).getTime()
  const endMs = parseLocalDateTime(endIso).getTime()
  return Math.round((endMs - startMs) / 60_000)
}

export function validateLessonWindow(
  startIso: string,
  endIso: string,
  now: Date = new Date(),
): string | null {
  const start = parseLocalDateTime(startIso)
  const end = parseLocalDateTime(endIso)
  if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) {
    return 'Inserisci una data e un orario validi.'
  }
  if (start.getTime() <= now.getTime()) {
    return 'La lezione deve iniziare nel futuro.'
  }
  const durationMinutes = getDurationMinutes(startIso, endIso)
  if (durationMinutes <= 0) {
    return "L'orario di fine deve essere successivo all'orario di inizio."
  }
  if (durationMinutes < MIN_LESSON_MINUTES) {
    return 'La durata minima della lezione è di 1 ora.'
  }
  if (durationMinutes > MAX_LESSON_MINUTES) {
    return 'La durata massima della lezione è di 2 ore e 30 minuti.'
  }
  return null
}

export function hasTimeOverlap(
  aStartIso: string,
  aEndIso: string,
  bStartIso: string,
  bEndIso: string,
): boolean {
  const aStart = parseLocalDateTime(aStartIso).getTime()
  const aEnd = parseLocalDateTime(aEndIso).getTime()
  const bStart = parseLocalDateTime(bStartIso).getTime()
  const bEnd = parseLocalDateTime(bEndIso).getTime()
  return aStart < bEnd && aEnd > bStart
}

export function canStudentCancel(lessonStartIso: string, now: Date = new Date()): boolean {
  const startMs = parseLocalDateTime(lessonStartIso).getTime()
  const cutoffMs = startMs - STUDENT_CANCEL_CUTOFF_MINUTES * 60_000
  return now.getTime() <= cutoffMs
}

export function canTeacherDelete(lessonStartIso: string, now: Date = new Date()): boolean {
  const startMs = parseLocalDateTime(lessonStartIso).getTime()
  return now.getTime() < startMs
}

export function isWithinThirtyMinutes(lessonStartIso: string, now: Date = new Date()): boolean {
  const startMs = parseLocalDateTime(lessonStartIso).getTime()
  const diffMs = startMs - now.getTime()
  return diffMs > 0 && diffMs < STUDENT_CANCEL_CUTOFF_MINUTES * 60_000
}

const DATE_FORMATTER = new Intl.DateTimeFormat('it-IT', {
  weekday: 'short',
  day: '2-digit',
  month: 'short',
  year: 'numeric',
})

const TIME_FORMATTER = new Intl.DateTimeFormat('it-IT', {
  hour: '2-digit',
  minute: '2-digit',
})

const DATETIME_FORMATTER = new Intl.DateTimeFormat('it-IT', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

export function formatDateLabel(iso: string): string {
  return DATE_FORMATTER.format(parseLocalDateTime(iso))
}

export function formatTimeRange(startIso: string, endIso: string): string {
  return `${TIME_FORMATTER.format(parseLocalDateTime(startIso))}–${TIME_FORMATTER.format(parseLocalDateTime(endIso))}`
}

export function formatDateTimeLabel(iso: string): string {
  return DATETIME_FORMATTER.format(parseLocalDateTime(iso))
}

export function formatDurationLabel(minutes: number): string {
  if (minutes <= 0) return '0 min'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours === 0) return `${mins} min`
  if (mins === 0) return `${hours}h`
  return `${hours}h ${pad2(mins)}m`
}
