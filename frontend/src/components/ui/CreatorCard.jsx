import React from 'react'
import clsx from 'clsx'
import { Badge } from './Badge'
import { formatShortNumber } from '../../utils/format'

export function CreatorCard({ creator }) {
  if (!creator) return null

  const {
    handle,
    display_name,
    follower_count,
    video_count,
    avg_engagement_rate,
    avatar_local_path,
    verified
  } = creator

  const initial = handle?.charAt(1)?.toUpperCase() ?? 'C'

  return (
    <div
      className={clsx(
        'flex flex-col rounded-xl border bg-white p-4 shadow-sm',
        'border-slate-200 hover:border-primary-400 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-primary-500',
        'transition-colors duration-200 ease-in-out'
      )}
    >
      <div className="mb-3 flex items-center gap-3">
        <div className="relative h-10 w-10 overflow-hidden rounded-full bg-slate-200 text-sm font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-200">
          {avatar_local_path ? (
            <img src={avatar_local_path} alt={handle} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full w-full items-center justify-center">{initial}</div>
          )}
          {verified && (
            <span className="absolute -right-1 -bottom-1 rounded-full bg-sky-500 p-0.5 text-[9px] text-white shadow-sm">
              ✓
            </span>
          )}
        </div>
        <div className="flex flex-col">
          <span className="text-xs font-semibold text-slate-900 dark:text-slate-50">
            {handle ?? '—'}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">
            {display_name ?? '—'}
          </span>
        </div>
      </div>
      <div className="mt-auto grid grid-cols-3 gap-2 text-center text-[11px]">
        <div className="rounded-md bg-slate-50 px-2 py-1 dark:bg-slate-800">
          <div className="text-[10px] uppercase tracking-wide text-slate-500 dark:text-slate-400">
            Followers
          </div>
          <div className="font-semibold text-slate-900 dark:text-slate-50">
            {formatShortNumber(follower_count)}
          </div>
        </div>
        <div className="rounded-md bg-slate-50 px-2 py-1 dark:bg-slate-800">
          <div className="text-[10px] uppercase tracking-wide text-slate-500 dark:text-slate-400">
            Videos
          </div>
          <div className="font-semibold text-slate-900 dark:text-slate-50">
            {video_count ?? '—'}
          </div>
        </div>
        <div className="rounded-md bg-slate-50 px-2 py-1 dark:bg-slate-800">
          <div className="text-[10px] uppercase tracking-wide text-slate-500 dark:text-slate-400">
            Eng Rate
          </div>
          <div className="font-semibold text-slate-900 dark:text-slate-50">
            {avg_engagement_rate != null ? `${avg_engagement_rate.toFixed(1)}%` : '—'}
          </div>
        </div>
      </div>
    </div>
  )
}

