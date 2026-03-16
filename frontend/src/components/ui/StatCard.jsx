import React from 'react'
import clsx from 'clsx'
import { SkeletonLoader } from './SkeletonLoader'

const colorBorder = {
  purple: 'border-l-4 border-l-purple-500',
  teal: 'border-l-4 border-l-teal-500',
  amber: 'border-l-4 border-l-amber-500',
  blue: 'border-l-4 border-l-blue-500'
}

const trendColor = {
  up: 'text-emerald-500',
  down: 'text-rose-500',
  neutral: 'text-slate-400'
}

export function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend = 'neutral',
  trendValue,
  color = 'purple',
  loading = false
}) {
  if (loading) {
    return <SkeletonLoader type="stat" count={1} />
  }

  const trendLabel =
    trend === 'up' ? '▲' : trend === 'down' ? '▼' : '■'

  return (
    <div
      className={clsx(
        'flex items-center gap-4 rounded-lg border bg-white p-4 shadow-sm',
        'border-slate-200 dark:border-slate-800 dark:bg-slate-900',
        'transition-colors duration-200 ease-in-out',
        colorBorder[color] || colorBorder.purple
      )}
    >
      {Icon && (
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-100">
          <Icon className="h-5 w-5" />
        </div>
      )}
      <div className="flex-1 space-y-1">
        <div className="text-xs font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400">
          {title ?? '—'}
        </div>
        <div className="text-2xl font-semibold text-slate-900 dark:text-slate-50">
          {value ?? '—'}
        </div>
        <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
          <span>{subtitle ?? '—'}</span>
          {trendValue != null && (
            <span className={clsx('inline-flex items-center gap-1', trendColor[trend])}>
              <span>{trendLabel}</span>
              <span>{trendValue}</span>
            </span>
          )}
        </div>
      </div>
    </div>
  )
}

