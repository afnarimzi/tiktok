import React from 'react'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  BarChart,
  Bar
} from 'recharts'
import { LayoutDashboard, Users, TrendingUp, Clock } from 'lucide-react'
import { useOverview } from '../hooks/useApi'
import { StatCard } from '../components/ui/StatCard'
import { SkeletonLoader } from '../components/ui/SkeletonLoader'
import { EmptyState } from '../components/ui/EmptyState'
import { formatNumber } from '../utils/format'

export default function Overview() {
  const { data, loading, error } = useOverview()

  if (loading && !data) {
    return (
      <div className="space-y-6">
        <SkeletonLoader type="stat" count={4} />
        <SkeletonLoader type="chart" count={1} />
        <SkeletonLoader type="chart" count={2} />
      </div>
    )
  }

  if (error) {
    return (
      <EmptyState
        variant="error"
        title="Unable to load overview"
        message={error}
      />
    )
  }

  const summary = data?.summary ?? {}

  const bestTimeLabel = summary.best_posting_hour || '—'

  const maxHashtag = (data?.top_hashtags || []).reduce(
    (max, h) => (h.video_count > max ? h.video_count : max),
    0
  )

  const maxSongUsage = (data?.trending_songs || []).reduce(
    (max, s) => (s.usage_count > max ? s.usage_count : max),
    0
  )

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
        <div>
          <h2 className="text-base font-semibold">Overview</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            High-level performance across your TikTok portfolio.
          </p>
        </div>
        <span className="inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-[11px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-200">
          Data: Jan 6 – Jan 13, 2025
        </span>
      </div>

      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total Videos"
          value={formatNumber(summary.total_videos)}
          subtitle={`${formatNumber(summary.total_views)} total views`}
          icon={LayoutDashboard}
          trend="up"
          trendValue="+8.4%"
          color="purple"
          loading={loading}
        />
        <StatCard
          title="Total Creators"
          value={formatNumber(summary.total_creators)}
          subtitle="Tracked profiles"
          icon={Users}
          trend="up"
          trendValue="+3.1%"
          color="teal"
          loading={loading}
        />
        <StatCard
          title="Avg Engagement Rate"
          value={summary.avg_engagement_rate != null ? `${summary.avg_engagement_rate}%` : '—'}
          subtitle="Across all tracked videos"
          icon={TrendingUp}
          trend="up"
          trendValue="+0.6 pts"
          color="blue"
          loading={loading}
        />
        <StatCard
          title="Best Post Time"
          value={bestTimeLabel}
          subtitle={`Best hashtag: ${summary.top_hashtag ?? '—'}`}
          icon={Clock}
          trend="neutral"
          trendValue=""
          color="amber"
          loading={loading}
        />
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">
          Post volume &amp; avg views by day
        </h3>
        <p className="mb-4 text-xs text-slate-500 dark:text-slate-400">
          Compare how often you post versus how many views you receive.
        </p>
        <div className="h-[300px]">
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data?.engagement_trends || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b1a" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis
                yAxisId="left"
                tick={{ fontSize: 10 }}
                label={{
                  value: 'Posts',
                  angle: -90,
                  position: 'insideLeft',
                  fontSize: 10
                }}
              />
              <YAxis
                yAxisId="right"
                orientation="right"
                tick={{ fontSize: 10 }}
                label={{
                  value: 'Avg Views',
                  angle: 90,
                  position: 'insideRight',
                  fontSize: 10
                }}
              />
              <Tooltip
                formatter={(value, name) =>
                  name === 'posts' ? [value, 'Posts'] : [formatNumber(value), 'Avg views']
                }
              />
              <Line
                yAxisId="left"
                type="monotone"
                dataKey="avg_views"
                name="Avg Views"
                stroke="#7c3aed"
                strokeWidth={2}
              />
              <Line
                yAxisId="right"
                type="monotone"
                dataKey="avg_likes"
                name="Avg Likes"
                stroke="#06b6d4"
                strokeDasharray="5 5"
                strokeWidth={2}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="mb-2 text-sm font-semibold">Trending Hashtags</h3>
          <p className="mb-4 text-xs text-slate-500 dark:text-slate-400">
            Top hashtags by video volume this week.
          </p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={(data?.top_hashtags || []).slice(0, 10)}
                layout="vertical"
                margin={{ left: 60 }}
              >
                <XAxis
                  type="number"
                  tickFormatter={(v) => `${(v / 1_000_000).toFixed(1)}M`}
                  tick={{ fontSize: 10 }}
                />
                <YAxis
                  type="category"
                  dataKey="hashtag"
                  tick={{ fontSize: 11 }}
                />
                <Tooltip
                  formatter={(v) => [`${formatNumber(v)} videos`, 'Volume']}
                />
                <Bar
                  dataKey="video_count"
                  radius={[0, 4, 4, 0]}
                  fill="#7c3aed"
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="mb-2 text-sm font-semibold">Trending Songs</h3>
          <p className="mb-4 text-xs text-slate-500 dark:text-slate-400">
            Sounds that are driving the most video usage.
          </p>
          <div className="space-y-3">
            {(data?.trending_songs || []).map((song) => {
              const width =
                maxSongUsage > 0
                  ? Math.max(8, (song.usage_count / maxSongUsage) * 100)
                  : 0
              return (
                <div
                  key={song.title}
                  className="space-y-1 rounded-md bg-slate-50 p-2 dark:bg-slate-800/60"
                >
                  <div className="flex items-center justify-between text-xs">
                    <div>
                      <div className="font-medium text-slate-900 dark:text-slate-50">
                        {song.title}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400">
                        {song.artist}
                      </div>
                    </div>
                    <span className="text-[11px] text-slate-500 dark:text-slate-300">
                      {formatNumber(song.usage_count)} uses
                    </span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
                    <div
                      className="h-full rounded-full bg-primary-500"
                      style={{ width: `${width}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </section>
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">
          Most used words in transcripts this week
        </h3>
        <p className="mb-4 text-xs text-slate-500 dark:text-slate-400">
          Vocabulary patterns across your top-performing videos.
        </p>
        <div className="h-64">
          {data?.top_keywords && data.top_keywords.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.top_keywords}>
                <XAxis dataKey="word" tick={{ fontSize: 10 }} angle={-45} textAnchor="end" height={60} />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#7c3aed" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-full items-center justify-center text-sm text-slate-500">
              No keyword data available
            </div>
          )}
        </div>
      </section>

      <div className="flex items-center justify-between rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-[11px] text-emerald-800 dark:border-emerald-900/60 dark:bg-emerald-950/40 dark:text-emerald-100">
        <span>
          Last scraped:{' '}
          <span className="font-medium">3 hours ago</span> —{' '}
          <span className="font-medium">
            {formatNumber(data?.scrape_records)} records collected
          </span>
        </span>
        <span className="inline-flex h-2 w-2 rounded-full bg-emerald-500" />
      </div>
    </div>
  )
}

