import React from 'react'
import clsx from 'clsx'

const colorMap = {
  purple: 'bg-purple-100 text-purple-800 dark:bg-purple-900/40 dark:text-purple-200',
  teal: 'bg-teal-100 text-teal-800 dark:bg-teal-900/40 dark:text-teal-200',
  amber: 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200',
  blue: 'bg-blue-100 text-blue-800 dark:bg-blue-900/40 dark:text-blue-200',
  green: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200',
  red: 'bg-rose-100 text-rose-800 dark:bg-rose-900/40 dark:text-rose-200',
  gray: 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200'
}

const sizeMap = {
  sm: 'text-xs px-2 py-0.5',
  md: 'text-xs px-2.5 py-0.5',
  lg: 'text-sm px-3 py-1'
}

export function Badge({ label, color = 'gray', size = 'md', className }) {
  return (
    <span
      className={clsx(
        'inline-flex items-center rounded-full font-medium',
        'transition-colors duration-200 ease-in-out',
        colorMap[color] || colorMap.gray,
        sizeMap[size] || sizeMap.md,
        className
      )}
    >
      {label ?? '—'}
    </span>
  )
}

