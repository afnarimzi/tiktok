import React from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { TopBar } from './TopBar'

const titles = {
  '/overview': 'Overview',
  '/gallery': 'Gallery',
  '/text-intelligence': 'Text Intelligence',
  '/analysis': 'Analysis',
  '/settings': 'Settings'
}

export function Layout() {
  const location = useLocation()
  const title = titles[location.pathname] ?? 'Dashboard'

  return (
    <div className="flex h-screen bg-slate-100 text-slate-900 dark:bg-slate-950 dark:text-slate-50">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar title={title} />
        <main className="flex-1 overflow-y-auto px-4 py-4 sm:px-6 sm:py-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

