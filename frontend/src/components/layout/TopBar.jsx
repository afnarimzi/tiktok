import React from 'react'
import { Bell, ChevronDown, Moon, Sun } from 'lucide-react'
import { Badge } from '../ui/Badge'
import { useTheme } from '../../context/ThemeContext'
import { getUser } from '../../hooks/useAuth'
import { formatRelativeTime } from '../../utils/format'

export function TopBar({ title, lastScrape }) {
  const { theme, toggleTheme } = useTheme()
  const user = getUser()
  const isDark = theme === 'dark'

  const showDot = false // can be wired to lastScrape difference later

  const role = user?.role ?? 'admin'

  return (
    <header className="flex h-14 items-center justify-between border-b border-slate-200 bg-white px-4 dark:border-slate-800 dark:bg-slate-900">
      <h1 className="text-sm font-semibold text-slate-900 dark:text-slate-50">
        {title}
      </h1>
      <div className="flex items-center gap-3 text-xs">
        <button
          type="button"
          onClick={toggleTheme}
          className="flex h-8 w-8 items-center justify-center rounded-full border border-slate-200 text-slate-600 transition-colors duration-200 ease-in-out hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
        >
          {isDark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>
        <button
          type="button"
          className="relative flex h-8 w-8 items-center justify-center rounded-full border border-slate-200 text-slate-600 transition-colors duration-200 ease-in-out hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
        >
          <Bell className="h-4 w-4" />
          {showDot && (
            <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-emerald-500" />
          )}
        </button>
        <div className="flex items-center gap-2 rounded-full border border-slate-200 px-2 py-1 text-xs text-slate-700 transition-colors duration-200 ease-in-out hover:bg-slate-50 dark:border-slate-700 dark:text-slate-100 dark:hover:bg-slate-800">
          <span className="hidden text-xs font-medium sm:inline">
            {user?.name ?? 'Admin User'}
          </span>
          <Badge
            size="sm"
            color={role === 'admin' ? 'purple' : role === 'analyst' ? 'blue' : 'gray'}
            label={role.toUpperCase()}
          />
          <ChevronDown className="h-3 w-3 text-slate-400" />
        </div>
      </div>
    </header>
  )
}

