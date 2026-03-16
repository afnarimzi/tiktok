import React from 'react'
import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Image,
  FileText,
  BarChart2,
  Settings as SettingsIcon
} from 'lucide-react'
import clsx from 'clsx'
import { Badge } from '../ui/Badge'
import { getUser, logout } from '../../hooks/useAuth'

const navItems = [
  { to: '/overview', label: 'Overview', icon: LayoutDashboard },
  { to: '/gallery', label: 'Gallery', icon: Image },
  { to: '/text-intelligence', label: 'Text Intel', icon: FileText },
  { to: '/analysis', label: 'Analysis', icon: BarChart2 },
  { to: '/settings', label: 'Settings', icon: SettingsIcon }
]

function roleColor(role) {
  if (role === 'admin') return 'purple'
  if (role === 'analyst') return 'blue'
  return 'gray'
}

export function Sidebar() {
  const user = getUser()
  const initial = user?.name?.charAt(0)?.toUpperCase() ?? 'A'

  return (
    <aside
      className={clsx(
        'flex h-full flex-col border-r border-slate-800 bg-slate-950 text-slate-200',
        'w-16 lg:w-60 transition-[width] duration-200 ease-in-out'
      )}
    >
      <div className="flex items-center gap-2 px-3 py-4 lg:px-4">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-sm font-bold">
          TI
        </div>
        <span className="hidden text-sm font-semibold lg:inline">
          TikTok Intelligence
        </span>
      </div>
      <nav className="mt-4 flex-1 space-y-1 px-1">
        {navItems.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                clsx(
                  'group flex items-center gap-3 rounded-md px-3 py-2 text-xs font-medium',
                  'transition-colors duration-200 ease-in-out',
                  isActive
                    ? 'bg-slate-900 text-slate-50'
                    : 'text-slate-400 hover:bg-slate-900 hover:text-slate-100'
                )
              }
            >
              {({ isActive }) => (
                <>
                  <span
                    className={clsx(
                      'inline-flex h-8 w-8 items-center justify-center rounded-md',
                      isActive
                        ? 'bg-slate-800 text-slate-50'
                        : 'bg-slate-900 text-slate-300 group-hover:bg-slate-800 group-hover:text-slate-50'
                    )}
                  >
                    <Icon className="h-4 w-4" />
                  </span>
                  <span className="hidden lg:inline">
                    {item.label}
                  </span>
                  {isActive && (
                    <span className="ml-auto hidden h-6 w-0.5 rounded-full bg-primary-500 lg:inline" />
                  )}
                </>
              )}
            </NavLink>
          )
        })}
      </nav>
      <div className="border-t border-slate-800 px-3 py-4 text-xs">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-800 text-sm font-semibold">
            {initial}
          </div>
          <div className="hidden flex-1 flex-col lg:flex">
            <span className="truncate font-medium">
              {user?.name ?? 'Admin User'}
            </span>
            <div className="mt-0.5">
              <Badge
                size="sm"
                color={roleColor(user?.role)}
                label={(user?.role ?? 'admin').toUpperCase()}
              />
            </div>
          </div>
        </div>
        <button
          type="button"
          onClick={logout}
          className="mt-3 hidden w-full rounded-md border border-slate-700 px-2 py-1 text-xs text-slate-300 transition-colors duration-200 ease-in-out hover:bg-slate-800 lg:block"
        >
          Logout
        </button>
      </div>
    </aside>
  )
}

