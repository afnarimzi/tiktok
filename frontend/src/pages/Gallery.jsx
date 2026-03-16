import React, { useMemo, useState } from 'react'
import { Tab } from '@headlessui/react'
import { useGallery, exportData } from '../hooks/useApi'
import { SkeletonLoader } from '../components/ui/SkeletonLoader'
import { EmptyState } from '../components/ui/EmptyState'
import { SearchInput } from '../components/ui/SearchInput'
import { ExportButton } from '../components/ui/ExportButton'
import { VideoCard } from '../components/ui/VideoCard'
import { CreatorCard } from '../components/ui/CreatorCard'
import { formatNumber } from '../utils/format'

const VIDEO_CATEGORIES = [
  'All',
  'Tech',
  'Food',
  'Fitness',
  'Travel',
  'Fashion',
  'Comedy',
  'Dance'
]

export default function Gallery() {
  const [page, setPage] = useState(1)
  const [tab, setTab] = useState('videos')
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState('Most Views')
  const [category, setCategory] = useState('All')

  const { data, loading, error } = useGallery({
    page,
    per_page: 20,
    tab,
    sort_by: sortBy,
    filter_handle: search,
    category
  })

  const totalPages = tab === 'videos' 
    ? (data?.pagination?.total_pages_transcripts ?? 1)
    : (data?.pagination?.total_pages_profiles ?? 1)

  const filteredVideos = useMemo(() => {
    let items = data?.transcripts || []
    if (search) {
      const q = search.toLowerCase()
      items = items.filter(
        (v) =>
          v.author_handle.toLowerCase().includes(q) ||
          v.description.toLowerCase().includes(q)
      )
    }
    if (category && category !== 'All') {
      items = items.filter(
        (v) => v.content_category?.toLowerCase() === category.toLowerCase()
      )
    }
    return items
  }, [data?.transcripts, search, category])

  const filteredCreators = useMemo(() => {
    let items = data?.profiles || []
    if (search) {
      const q = search.toLowerCase()
      items = items.filter(
        (c) =>
          c.handle.toLowerCase().includes(q) ||
          c.display_name.toLowerCase().includes(q)
      )
    }
    return items
  }, [data?.profiles, search])

  const handleExport = (fmt) => exportData(tab, fmt)

  const activeItems = tab === 'videos' ? filteredVideos : filteredCreators

  if (loading && !data) {
    return <SkeletonLoader type="card" count={8} />
  }

  if (error) {
    return (
      <EmptyState
        variant="error"
        title="Unable to load gallery"
        message={error}
      />
    )
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
        <div>
          <h2 className="text-base font-semibold">Gallery</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Explore your top-performing videos and creators.
          </p>
        </div>
        <span className="inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-[11px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-200">
          {formatNumber(data?.pagination?.total_transcripts || 0)} videos tracked
        </span>
      </div>

      <div className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-3 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <Tab.Group
            selectedIndex={tab === 'videos' ? 0 : 1}
            onChange={(idx) => setTab(idx === 0 ? 'videos' : 'creators')}
          >
            <Tab.List className="inline-flex rounded-full bg-slate-100 p-1 text-xs dark:bg-slate-800">
              <Tab
                className={({ selected }) =>
                  [
                    'w-24 rounded-full px-3 py-1.5 font-medium transition-colors duration-200 ease-in-out',
                    selected
                      ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-900 dark:text-slate-50'
                      : 'text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-100'
                  ].join(' ')
                }
              >
                Videos
              </Tab>
              <Tab
                className={({ selected }) =>
                  [
                    'w-24 rounded-full px-3 py-1.5 font-medium transition-colors duration-200 ease-in-out',
                    selected
                      ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-900 dark:text-slate-50'
                      : 'text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-100'
                  ].join(' ')
                }
              >
                Creators
              </Tab>
            </Tab.List>
          </Tab.Group>
          <div className="flex flex-1 flex-col gap-2 sm:flex-row sm:items-center sm:justify-end">
            <SearchInput
              value={search}
              onChange={setSearch}
              placeholder={
                tab === 'videos'
                  ? 'Search by handle or keyword'
                  : 'Search creators'
              }
              className="w-full sm:max-w-xs"
            />
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="w-full rounded-md border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm outline-none transition-colors duration-200 ease-in-out focus:border-primary-500 focus:ring-1 focus:ring-primary-500 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-50 sm:w-44"
            >
              {tab === 'videos' ? (
                <>
                  <option>Most Views</option>
                  <option>Most Likes</option>
                  <option>Highest Engagement</option>
                  <option>Newest</option>
                </>
              ) : (
                <>
                  <option>Most Followers</option>
                  <option>Highest Engagement</option>
                  <option>Most Videos</option>
                </>
              )}
            </select>
            <ExportButton onExport={handleExport} />
          </div>
        </div>

        {tab === 'videos' && (
          <div className="flex flex-wrap gap-2">
            {VIDEO_CATEGORIES.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategory(cat)}
                className={`rounded-full px-3 py-1 text-[11px] font-medium transition-colors duration-200 ease-in-out ${
                  category === cat
                    ? 'bg-primary-600 text-white'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        )}
      </div>

      {loading && (
        <SkeletonLoader type="card" count={8} />
      )}

      {!loading && activeItems.length === 0 && (
        <EmptyState
          title="No results"
          message="Try adjusting your filters or search query."
        />
      )}

      {!loading && activeItems.length > 0 && (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {tab === 'videos'
            ? filteredVideos.map((video) => (
                <VideoCard key={video.video_id} video={video} />
              ))
            : filteredCreators.map((creator) => (
                <CreatorCard key={creator.handle} creator={creator} />
              ))}
        </div>
      )}

      <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-600 shadow-sm dark:border-slate-800 dark:bg-slate-900 dark:text-slate-200">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="rounded-md border border-slate-200 px-2 py-1 text-xs disabled:opacity-40 dark:border-slate-700"
          >
            Previous
          </button>
          <button
            type="button"
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page === totalPages}
            className="rounded-md border border-slate-200 px-2 py-1 text-xs disabled:opacity-40 dark:border-slate-700"
          >
            Next
          </button>
        </div>
        <div className="text-[11px]">
          Page <span className="font-semibold">{page}</span> of{' '}
          <span className="font-semibold">{totalPages}</span>
        </div>
      </div>
    </div>
  )
}

