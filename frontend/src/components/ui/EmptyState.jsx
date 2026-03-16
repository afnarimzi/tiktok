import React from 'react'
import clsx from 'clsx'

export function EmptyState({
  icon: Icon,
  title,
  message,
  actionLabel,
  onAction,
  variant = 'default'
}) {
  const colorClasses =
    variant === 'error'
      ? 'border-rose-200 bg-rose-50 text-rose-800 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-100'
      : 'border-slate-200 bg-slate-50 text-slate-700 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-100'

  return (
    <div
      className={clsx(
        'flex flex-col items-center justify-center rounded-xl border px-6 py-10 text-center',
        'transition-colors duration-200 ease-in-out',
        colorClasses
      )}
    >
      {Icon && (
        <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-300">
          <Icon className="h-6 w-6" />
        </div>
      )}
      <h3 className="mb-1 text-sm font-semibold">{title ?? 'Nothing to display'}</h3>
      <p className="mb-4 text-xs text-slate-500 dark:text-slate-400">
        {message ?? 'No data available for this view.'}
      </p>
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="inline-flex items-center rounded-md bg-primary-600 px-3 py-1.5 text-xs font-medium text-white shadow-sm transition-colors duration-200 ease-in-out hover:bg-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 dark:focus:ring-offset-slate-900"
        >
          {actionLabel}
        </button>
      )}
    </div>
  )
}

