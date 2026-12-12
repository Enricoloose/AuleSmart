import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import {
  canStudentCancel,
  canTeacherDelete,
  formatDurationLabel,
  getDurationMinutes,
  hasTimeOverlap,
  toNaiveIsoDateTime,
  validateLessonWindow,
} from './dateUtils.ts'

describe('dateUtils business rules', () => {
  it('validates lesson duration boundaries (60 to 150 minutes)', () => {
    const now = new Date('2026-12-10T08:00:00')

    assert.equal(
      validateLessonWindow('2026-12-10T09:00:00', '2026-12-10T10:00:00', now),
      null,
    )
    assert.equal(
      validateLessonWindow('2026-12-10T09:00:00', '2026-12-10T11:30:00', now),
      null,
    )
    assert.notEqual(
      validateLessonWindow('2026-12-10T09:00:00', '2026-12-10T09:59:00', now),
      null,
    )
    assert.notEqual(
      validateLessonWindow('2026-12-10T09:00:00', '2026-12-10T11:31:00', now),
      null,
    )
    assert.notEqual(
      validateLessonWindow('2026-12-10T08:00:00', '2026-12-10T09:30:00', now),
      null,
    )
  })

  it('detects half-open interval overlaps without false positives on adjacent slots', () => {
    assert.equal(
      hasTimeOverlap(
        '2026-12-10T09:00:00',
        '2026-12-10T11:00:00',
        '2026-12-10T11:00:00',
        '2026-12-10T13:00:00',
      ),
      false,
    )
    assert.equal(
      hasTimeOverlap(
        '2026-12-10T09:00:00',
        '2026-12-10T11:00:00',
        '2026-12-10T10:30:00',
        '2026-12-10T12:00:00',
      ),
      true,
    )
  })

  it('enforces student 30-minute cancellation cutoff and teacher start-time cutoff', () => {
    const start = '2026-12-10T10:00:00'

    assert.equal(canStudentCancel(start, new Date('2026-12-10T09:30:00')), true)
    assert.equal(canStudentCancel(start, new Date('2026-12-10T09:30:01')), false)

    assert.equal(canTeacherDelete(start, new Date('2026-12-10T09:59:59')), true)
    assert.equal(canTeacherDelete(start, new Date('2026-12-10T10:00:00')), false)
  })

  it('formats naive ISO datetime and durations cleanly', () => {
    assert.equal(toNaiveIsoDateTime('2026-12-10', '09:30'), '2026-12-10T09:30:00')
    assert.equal(getDurationMinutes('2026-12-10T09:00:00', '2026-12-10T11:30:00'), 150)
    assert.equal(formatDurationLabel(150), '2h 30m')
    assert.equal(formatDurationLabel(60), '1h')
  })
})
