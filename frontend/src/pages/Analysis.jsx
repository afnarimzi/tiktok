import React, { useMemo } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, ReferenceLine,
  ScatterChart, Scatter, ZAxis
} from 'recharts';
import mockData from '../mock/analysis.json';
import { formatNumber } from '../utils/format';

export default function Analysis() {
  const heatmapData = mockData.best_post_heatmap;
  const allValues = heatmapData.flatMap(d => d.hours);
  const minViews = Math.min(...allValues);
  const maxViews = Math.max(...allValues);

  const getHeatmapColor = (value) => {
    const ratio = (value - minViews) / (maxViews - minViews || 1);
    const r = Math.round(237 - ratio * (237 - 76));
    const g = Math.round(233 - ratio * (233 - 29));
    const b = Math.round(254 - ratio * (254 - 149));
    return `rgb(${r}, ${g}, ${b})`;
  };

  const colLabels = ['12AM', '3AM', '6AM', '9AM', '12PM', '3PM', '6PM', '9PM'];
  
  const avgEng = useMemo(() => {
    return mockData.engagement_trends.reduce((sum, item) => sum + item.avg_engagement, 0) / mockData.engagement_trends.length;
  }, []);

  const maxEngRate = useMemo(() => {
    return Math.max(...mockData.creator_leaderboard.map(c => c.engagement_rate));
  }, []);

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-semibold text-gray-900 dark:text-white">Analysis</h1>
        <p className="text-sm text-gray-500 mt-1">Deep dive into content performance metrics</p>
      </div>

      {/* 1. Posting time heatmap */}
      <div className="bg-white rounded-xl p-6 mb-6 border border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900 mb-1">Best Time to Post</h2>
        <p className="text-sm text-gray-500 mb-6">Average views by day and hour</p>
        
        <div className="flex">
          <div className="w-16 flex-shrink-0"></div>
          <div className="flex-1 grid text-xs text-gray-500 mb-2" style={{ gridTemplateColumns: 'repeat(8, minmax(0, 1fr))' }}>
            {colLabels.map(label => (
              <div key={label} className="text-left">{label}</div>
            ))}
          </div>
        </div>

        {heatmapData.map((rowData) => (
          <div key={rowData.day} className="flex items-center mb-1">
            <div className="w-16 text-xs text-gray-500 pr-2 text-right">{rowData.day.slice(0, 3)}</div>
            <div className="flex-1 grid gap-1" style={{ gridTemplateColumns: 'repeat(24, minmax(0, 1fr))' }}>
              {rowData.hours.map((val, j) => (
                <div
                  key={j}
                  className="h-8 rounded-sm hover:ring-2 hover:ring-purple-400 cursor-pointer"
                  style={{ backgroundColor: getHeatmapColor(val) }}
                  title={`${rowData.day} ${j}:00 - ${formatNumber(val)} views`}
                />
              ))}
            </div>
          </div>
        ))}

        <div className="flex gap-4 mt-6">
          {mockData.top_posting_slots.map(slot => (
            <div key={slot.label} className="bg-green-50 border border-green-200 rounded-lg p-3 flex-1 text-center">
              <div className="text-green-800 font-semibold">{slot.label}</div>
              <div className="text-green-600 text-sm">{formatNumber(slot.avg_views)} avg views</div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* 2. Weekly engagement trend */}
        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-1">Weekly Engagement Trend</h2>
          <p className="text-sm text-gray-500 mb-6">Average engagement rate over the last 7 days</p>
          <ResponsiveContainer width="100%" height={280}>
            <AreaChart data={mockData.engagement_trends} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="date" />
              <YAxis domain={['auto', 'auto']} />
              <RechartsTooltip />
              <ReferenceLine y={avgEng} label="avg" stroke="#9CA3AF" strokeDasharray="3 3" />
              <Area type="monotone" dataKey="avg_engagement" stroke="#7C3AED" fill="#7C3AED" fillOpacity={0.3} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* 4. Volume vs engagement scatter chart */}
        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 mb-1">Volume vs Engagement</h2>
          <p className="text-sm text-gray-500 mb-6">Post count mapped to engagement rate</p>
          <ResponsiveContainer width="100%" height={300}>
            <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" dataKey="post_count" name="Videos" unit=" vids" />
              <YAxis type="number" dataKey="engagement_rate" name="Engagement Rate" unit="%" />
              <ZAxis type="category" dataKey="handle" name="Creator" />
              <RechartsTooltip cursor={{ strokeDasharray: '3 3' }} />
              <Scatter name="Creators" data={mockData.content_volume_scatter} fill="#7C3AED" />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* 3. Creator leaderboard table */}
      <div className="bg-white rounded-xl p-6 border border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900 mb-1">Creator Leaderboard</h2>
        <p className="text-sm text-gray-500 mb-6">Top performing creators in your niche</p>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b-2 text-left text-sm text-gray-500">
                <th className="py-2 pl-4">Rank</th>
                <th>Handle</th>
                <th>Followers</th>
                <th>Avg Views</th>
                <th>Engagement Rate</th>
                <th>Videos</th>
              </tr>
            </thead>
            <tbody>
              {mockData.creator_leaderboard.map((creator, idx) => {
                let borderLeft = '';
                if (idx === 0) borderLeft = '4px solid #FBBF24'; // Gold
                else if (idx === 1) borderLeft = '4px solid #9CA3AF'; // Silver
                else if (idx === 2) borderLeft = '4px solid #B45309'; // Bronze
                else borderLeft = '4px solid transparent';

                return (
                  <tr key={creator.handle} className="border-b border-gray-100 mt-1" style={{ borderLeft }}>
                    <td className="py-3 pl-4">{creator.rank}</td>
                    <td className="font-medium text-gray-900">{creator.handle}</td>
                    <td className="text-gray-600">{formatNumber(creator.followers)}</td>
                    <td className="text-gray-600">{formatNumber(creator.avg_views)}</td>
                    <td>
                      <div className="flex items-center gap-2">
                        <span className="text-gray-700 w-10">{creator.engagement_rate}%</span>
                        <div className="h-2 bg-gray-100 rounded flex-1 max-w-[60px]">
                          <div 
                            className="h-full bg-green-500 rounded" 
                            style={{ width: `${(creator.engagement_rate / maxEngRate) * 100}%` }} 
                          />
                        </div>
                      </div>
                    </td>
                    <td className="text-gray-600">{creator.videos}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
