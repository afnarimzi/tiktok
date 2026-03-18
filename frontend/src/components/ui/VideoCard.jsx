import React, { useState } from 'react'
import { Eye, Heart, MessageCircle } from 'lucide-react'
import clsx from 'clsx'
import { formatShortNumber, formatRelativeTime } from '../../utils/format'

export function VideoCard({ video }) {
  const [imgError, setImgError] = useState(false)

  if (!video) return null

  const {
    thumbnail_url,
    author_handle,
    description,
    views,
    likes,
    comments,
    engagement_rate,
    posted_at
  } = video

  // Debug logging
  console.log('VideoCard rendering:', {
    video_id: video.video_id,
    thumbnail_url,
    author_handle,
    imgError
  });

  let engagementLabel = 'Low'
  let badgeClass =
    'bg-rose-100 text-rose-700 dark:bg-rose-900/50 dark:text-rose-200'
  if (engagement_rate > 5) {
    engagementLabel = 'High'
    badgeClass =
      'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/50 dark:text-emerald-200'
  } else if (engagement_rate >= 2) {
    engagementLabel = 'Medium'
    badgeClass =
      'bg-amber-100 text-amber-800 dark:bg-amber-900/50 dark:text-amber-200'
  }

  return (
    <div
      className={clsx(
        'group flex flex-col overflow-hidden rounded-xl border bg-white shadow-sm',
        'border-slate-200 dark:border-slate-800 dark:bg-slate-900',
        'transition-transform duration-200 ease-in-out hover:-translate-y-1 hover:shadow-md'
      )}
    >
      <div className="relative aspect-[3/4] w-full overflow-hidden bg-slate-200 dark:bg-slate-800">
        {!imgError && thumbnail_url ? (
          <img
            src={thumbnail_url}
            alt={description ?? author_handle}
            onError={() => {
              console.error('Image failed to load:', thumbnail_url);
              setImgError(true);
            }}
            onLoad={() => {
              console.log('Image loaded successfully:', thumbnail_url);
            }}
            className="h-full w-full object-cover transition-transform duration-200 ease-in-out group-hover:scale-105"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-4xl font-semibold text-slate-500 uppercase">
            {author_handle?.startsWith('@') ? author_handle.charAt(1) : author_handle?.charAt(0) ?? 'T'}
          </div>
        )}
        <span
          className={clsx(
            'absolute bottom-2 right-2 rounded-full px-2 py-0.5 text-xs font-medium',
            badgeClass
          )}
        >
          {engagementLabel}
        </span>
      </div>
      <div className="flex flex-1 flex-col space-y-2 p-3">
        <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
          <span className="font-semibold text-slate-900 dark:text-slate-50">
            {author_handle ?? '—'}
          </span>
          <span>{formatRelativeTime(posted_at)}</span>
        </div>
        <p className="line-clamp-2 text-xs text-slate-700 dark:text-slate-200">
          {description ?? '—'}
        </p>
        <div className="mt-auto flex items-center justify-between pt-1 text-[11px] text-slate-500 dark:text-slate-400">
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1">
              <Eye className="h-3 w-3" />
              {formatShortNumber(views)}
            </span>
            <span className="inline-flex items-center gap-1">
              <Heart className="h-3 w-3" />
              {formatShortNumber(likes)}
            </span>
            <span className="inline-flex items-center gap-1">
              <MessageCircle className="h-3 w-3" />
              {formatShortNumber(comments)}
            </span>
          </div>
          <span className="text-xs font-medium text-slate-700 dark:text-slate-200">
            {engagement_rate != null ? `${engagement_rate.toFixed(1)}%` : '—'}
          </span>
        </div>
      </div>
    </div>
  )
}

