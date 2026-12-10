import React from 'react'

interface LessonCapacityMeterProps {
  enrolledCount: number
  capacity: number
}

export const LessonCapacityMeter: React.FC<LessonCapacityMeterProps> = ({
  enrolledCount,
  capacity,
}) => {
  const remaining = Math.max(0, capacity - enrolledCount)
  const occupancyRatio = capacity > 0 ? Math.min(1, enrolledCount / capacity) : 1
  const isFull = remaining === 0

  return (
    <div className="capacity-meter">
      <div className="capacity-meter__numbers">
        <span className={isFull ? 'capacity-meter__remaining is-full' : 'capacity-meter__remaining'}>
          {remaining} {remaining === 1 ? 'posto residuo' : 'posti residui'}
        </span>
        <span className="capacity-meter__total">
          {enrolledCount}/{capacity} capienza
        </span>
      </div>
      <div className="capacity-meter__track" aria-hidden="true">
        <div
          className={isFull ? 'capacity-meter__fill is-full' : 'capacity-meter__fill'}
          style={{ width: `${Math.round(occupancyRatio * 100)}%` }}
        />
      </div>
    </div>
  )
}

export default LessonCapacityMeter
