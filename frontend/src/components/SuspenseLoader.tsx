import React, { Suspense } from 'react'

interface SuspenseLoaderProps {
  children: React.ReactNode
  rows?: number
}

const SkeletonFallback: React.FC<{ rows: number }> = ({ rows }) => (
  <div className="skeleton-panel" aria-busy="true" aria-label="Caricamento in corso">
    <div className="skeleton-bar skeleton-bar--title" />
    {Array.from({ length: rows }).map((_, index) => (
      <div key={index} className="skeleton-row">
        <div className="skeleton-bar skeleton-bar--time" />
        <div className="skeleton-bar skeleton-bar--body" />
        <div className="skeleton-bar skeleton-bar--action" />
      </div>
    ))}
  </div>
)

export const SuspenseLoader: React.FC<SuspenseLoaderProps> = ({ children, rows = 4 }) => {
  return <Suspense fallback={<SkeletonFallback rows={rows} />}>{children}</Suspense>
}

export default SuspenseLoader
