import React, { useEffect, useState, useMemo } from 'react'
import { SkeletonLoader } from '../components/ui/SkeletonLoader'
import { EmptyState } from '../components/ui/EmptyState'

export default function TextIntelligence() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [sortKey, setSortKey] = useState('count')
  const [sortDir, setSortDir] = useState('desc')

  useEffect(() => {
    let active = true
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('tt_intel_token')
        const response = await fetch('/api/text-intelligence', {
          headers: { Authorization: `Bearer ${token}` }
        })
        if (!response.ok) throw new Error('Failed to fetch data')
        const result = await response.json()
        console.log('Text intel data:', result)
        
        // Ensure data structures exist and have necessary fields
        if (result.keywords) {
          const topCount = result.keywords[0]?.count || 1
          result.keywords.forEach((k, i) => {
            if (k.rank === undefined) k.rank = i + 1
            if (k.percentage === undefined) k.percentage = ((k.count / topCount) * 100).toFixed(1)
          })
        }
        if (result.bigrams) {
          result.bigrams.forEach((b, i) => {
            if (b.rank === undefined) b.rank = i + 1
          })
        }
        
        if (active) setData(result)
      } catch (err) {
        if (active) setError(err.message)
      } finally {
        if (active) setLoading(false)
      }
    }
    fetchData()
    return () => { active = false }
  }, [])

  const filteredKeywords = useMemo(() => {
    if (!data?.keywords) return []
    let kw = [...data.keywords]
    if (searchTerm) {
      kw = kw.filter(k => k.word.toLowerCase().includes(searchTerm.toLowerCase()))
    }
    kw.sort((a, b) => {
      const mult = sortDir === 'desc' ? -1 : 1
      return (a[sortKey] > b[sortKey] ? 1 : -1) * mult
    })
    return kw
  }, [data?.keywords, searchTerm, sortKey, sortDir])

  const maxHashtagCount = useMemo(() => {
    if (!data?.hashtags) return 1
    const max = Math.max(...data.hashtags.map(h => h.video_count))
    return max > 0 ? max : 1
  }, [data?.hashtags])

  const sortBy = (key) => {
    if (sortKey === key) {
      setSortDir(sortDir === 'desc' ? 'asc' : 'desc')
    } else {
      setSortKey(key)
      setSortDir('desc')
    }
  }

  const getRankColor = (rank) => {
    if (rank === 1) return 'bg-amber-500' // Gold
    if (rank === 2) return 'bg-gray-400'  // Silver
    if (rank === 3) return 'bg-amber-600' // Bronze
    return 'bg-purple-600'
  }

  if (loading) {
    return (
      <div className="p-6 space-y-6">
        <SkeletonLoader type="card" count={4} />
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-6">
        <EmptyState variant="error" title="Failed to load Text Intelligence" message={error} />
      </div>
    )
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-semibold text-gray-900 dark:text-white">Text Intelligence</h1>
        <p className="text-sm text-gray-500 mt-1">Keyword and language patterns from video transcripts</p>
      </div>

      <div className="space-y-6 font-sans">
        
        {/* Word Cloud */}
        <div className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm dark:bg-slate-900 dark:border-slate-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">Most used words this week</h2>
          <p className="text-sm text-gray-500 mb-5">Size and darkness = frequency of use in transcripts</p>
          <div className="flex flex-wrap items-center gap-2 min-h-[120px] p-4 bg-gray-50 dark:bg-slate-800 rounded-lg">
            {(data?.word_cloud_data || []).map((item, idx) => {
              const val = item.value || 1;
              const size = Math.max(12, Math.min(42, val * 0.45));
              const weight = val > 60 ? '700' : val > 40 ? '600' : '500';
              const r = Math.round(76 - (val/89)*50);
              const g = Math.round(29 - (val/89)*20);
              const b = Math.round(149 - (val/89)*80);
              return (
                <span
                  key={idx}
                  style={{
                    fontSize: `${size}px`,
                    fontWeight: weight,
                    color: `rgb(${r}, ${g}, ${b})`,
                    padding: '4px 6px',
                    cursor: 'default',
                    display: 'inline-block'
                  }}
                  className="transition-transform hover:scale-110"
                >
                  {item.text}
                </span>
              )
            })}
          </div>
        </div>

        {/* Keyword Table */}
        <div className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm dark:bg-slate-900 dark:border-slate-800">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-4 gap-4">
            <div>
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">Keyword frequency</h2>
              <p className="text-sm text-gray-500">Click column headers to sort</p>
            </div>
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search keywords..."
              className="px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-500 w-full sm:w-48 dark:bg-slate-800 dark:border-slate-700 dark:text-white"
            />
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-gray-500 border-b-2 border-gray-200 dark:border-gray-700 dark:text-gray-400">
                <tr>
                  <th onClick={() => sortBy('rank')} className="px-3 py-3 font-semibold cursor-pointer hover:text-gray-900 dark:hover:text-white">Rank</th>
                  <th onClick={() => sortBy('word')} className="px-3 py-3 font-semibold cursor-pointer hover:text-gray-900 dark:hover:text-white">Word</th>
                  <th onClick={() => sortBy('count')} className="px-3 py-3 font-semibold text-right cursor-pointer hover:text-gray-900 dark:hover:text-white">Count</th>
                  <th onClick={() => sortBy('percentage')} className="px-3 py-3 font-semibold text-right cursor-pointer hover:text-gray-900 dark:hover:text-white">% of top</th>
                  <th className="px-3 py-3 font-semibold">Frequency bar</th>
                </tr>
              </thead>
              <tbody>
                {filteredKeywords.map((kw, idx) => (
                  <tr key={idx} className="border-b border-gray-50 dark:border-gray-800">
                    <td className="px-3 py-3 text-gray-500 dark:text-gray-400">{kw.rank}</td>
                    <td className="px-3 py-3 font-semibold text-gray-900 dark:text-white">{kw.word}</td>
                    <td className="px-3 py-3 text-right text-gray-900 dark:text-white">{kw.count}</td>
                    <td className="px-3 py-3 text-right text-gray-500 dark:text-gray-400">{kw.percentage}%</td>
                    <td className="px-3 py-3 w-48">
                      <div className="h-2 bg-gray-100 rounded-full w-40 dark:bg-gray-700">
                        <div 
                          className="h-full bg-purple-600 rounded-full"
                          style={{ width: `${Math.min(100, kw.percentage)}%` }}
                        ></div>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Hashtags and Phrases Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          
          {/* Hashtag Rankings */}
          <div className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm dark:bg-slate-900 dark:border-slate-800">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">Top hashtags</h2>
            <p className="text-sm text-gray-500 mb-5">Ranked by total video usage</p>
            <div className="space-y-4">
              {(data?.hashtags || []).slice(0, 10).map((tag, idx) => {
                const rank = tag.rank || (idx + 1)
                const rankColor = getRankColor(rank)
                const width = Math.max(5, Math.min(100, (tag.video_count / maxHashtagCount) * 100))
                
                return (
                  <div key={idx} className="flex items-center gap-3">
                    <span className={`w-7 h-7 rounded-full text-white text-xs font-bold flex items-center justify-center ${rankColor}`}>
                      {rank}
                    </span>
                    <span className="w-32 font-semibold text-sm text-gray-900 dark:text-white truncate" title={tag.hashtag}>
                      {tag.hashtag}
                    </span>
                    <div className="flex-1 h-2.5 bg-gray-100 rounded-full dark:bg-gray-700">
                      <div 
                        className="h-full rounded-full bg-gradient-to-r from-purple-600 to-purple-400"
                        style={{ width: `${width}%` }}
                      ></div>
                    </div>
                    <span className="w-20 text-right text-xs text-gray-500 dark:text-gray-400">
                      {(tag.video_count / 1000000).toFixed(1)}M vids
                    </span>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Common Phrases */}
          <div className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm dark:bg-slate-900 dark:border-slate-800">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">Common phrases</h2>
            <p className="text-sm text-gray-500 mb-5">Most repeated two-word combinations</p>
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-gray-500 border-b-2 border-gray-200 dark:border-gray-700 dark:text-gray-400">
                <tr>
                  <th className="py-2 pl-2">Rank</th>
                  <th className="py-2 pl-2">Phrase</th>
                  <th className="py-2 pr-2 text-right">Count</th>
                </tr>
              </thead>
              <tbody>
                {(data?.bigrams || []).slice(0, 10).map((b, idx) => (
                  <tr key={idx} className={`border-b border-gray-50 dark:border-gray-800 ${idx % 2 === 0 ? 'bg-gray-50/50 dark:bg-slate-800/50' : ''}`}>
                    <td className="p-2 text-gray-500 dark:text-gray-400">{b.rank || (idx + 1)}</td>
                    <td className="p-2 font-medium text-gray-900 dark:text-white">"{b.phrase}"</td>
                    <td className="p-2 text-right font-semibold text-purple-600 dark:text-purple-400">{b.count}x</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

        </div>
      </div>
    </div>
  )
}
