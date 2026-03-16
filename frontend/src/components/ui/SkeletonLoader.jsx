import React from 'react'
import clsx from 'clsx'

export function SkeletonLoader({ type = 'card', count = 1, className }) {
  const items = Array.from({ length: count })

  const base = 'animate-pulse rounded-md bg-slate-200 dark:bg-slate-800/80'

  const renderItem = (idx) => {
    if (type === 'stat') {
      return (
        <div key={idx} className={clsx(base, 'h-20 w-full', className)} />
      )
    }
    if (type === 'table-row') {
      return (
        <div key={idx} className={clsx(base, 'h-8 w-full', className)} />
      )
    }
    if (type === 'chart') {
      return (
        <div key={idx} className={clsx(base, 'h-64 w-full', className)} />
      )
    }
    // card
    return (
      <div
        key={idx}
        className={clsx(
          'rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900',
          'space-y-3 transition-colors duration-200 ease-in-out',
          className
        )}
      >
        <div className={clsx(base, 'h-40 w-full rounded-md')} />
        <div className="space-y-2">
          <div className={clsx(base, 'h-4 w-2/3')} />
          <div className={clsx(base, 'h-3 w-1/2')} />
          <div className={clsx(base, 'h-3 w-1/3')} />
        </div>
      </div>
    )
  }

  return <div className="space-y-3">{items.map((_, i) => renderItem(i))}</div>
}

