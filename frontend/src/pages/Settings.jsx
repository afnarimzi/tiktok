import React from 'react'
import { getUser } from '../hooks/useAuth'
import { useTheme } from '../context/ThemeContext'
import { useToast } from '../components/ui/ToastContext'
import { Badge } from '../components/ui/Badge'

export default function Settings() {
  const user = getUser()
  const { theme, toggleTheme } = useTheme()
  const toast = useToast()
  const [healthStatus, setHealthStatus] = React.useState('checking')

  React.useEffect(() => {
    let active = true
    const checkHealth = async () => {
      try {
        const token = localStorage.getItem('tt_intel_token')
        const res = await fetch('/health', {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        if (!res.ok) throw new Error()
        const data = await res.json()
        if (active) setHealthStatus(data.status === 'healthy' ? 'connected' : 'error')
      } catch (err) {
        if (active) setHealthStatus('error')
      }
    }
    checkHealth()
    return () => { active = false }
  }, [])

  const triggerScrape = () => {
    toast.info('Manual scrape will be available once backend is connected.')
  }

  const roleColor = user?.role === 'admin' ? 'purple' : user?.role === 'analyst' ? 'blue' : 'gray'

  return (
    <div className="space-y-5">
      <h2 className="text-base font-semibold text-slate-900 dark:text-slate-50">
        Settings
      </h2>

      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">Account</h3>
        <div className="flex items-center gap-3 text-xs">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-200 text-sm font-semibold text-slate-800 dark:bg-slate-800 dark:text-slate-100">
            {user?.name?.charAt(0)?.toUpperCase() ?? 'A'}
          </div>
          <div className="flex-1">
            <div className="font-medium text-slate-900 dark:text-slate-50">
              {user?.name ?? 'Admin User'}
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400">
              {user?.email ?? 'admin@demo.com'}
            </div>
          </div>
          <Badge size="sm" color={roleColor} label={(user?.role ?? 'admin').toUpperCase()} />
          <button
            type="button"
            className="rounded-md border border-slate-200 px-3 py-1 text-[11px] text-slate-700 transition-colors duration-200 ease-in-out hover:bg-slate-100 dark:border-slate-700 dark:text-slate-100 dark:hover:bg-slate-800"
          >
            Change password
          </button>
        </div>
      </section>

      <section className="space-y-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm text-xs dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-semibold">API configuration</h3>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              API key
            </div>
            <div className="mt-1 font-mono text-slate-800 dark:text-slate-100">
              sk-****1234
            </div>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Credits remaining
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">32</div>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Last scrape
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              3 hours ago
            </div>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Next scheduled scrape
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              Today at 18:00
            </div>
          </div>
        </div>
        <button
          type="button"
          onClick={triggerScrape}
          className="mt-3 inline-flex items-center rounded-md bg-primary-600 px-3 py-1.5 text-[11px] font-medium text-white shadow-sm transition-colors duration-200 ease-in-out hover:bg-primary-500"
        >
          Trigger manual scrape
        </button>
      </section>

      <section className="flex flex-col items-start justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 text-xs shadow-sm dark:border-slate-800 dark:bg-slate-900 sm:flex-row sm:items-center">
        <div>
          <h3 className="text-sm font-semibold">Theme preferences</h3>
          <p className="text-[11px] text-slate-500 dark:text-slate-400">
            Choose between light and dark mode.
          </p>
        </div>
        <button
          type="button"
          onClick={toggleTheme}
          className={`relative inline-flex h-7 w-14 items-center rounded-full border border-slate-300 bg-slate-100 transition-colors duration-200 ease-in-out dark:border-slate-700 dark:bg-slate-800`}
        >
          <span
            className={`inline-block h-5 w-5 transform rounded-full bg-white shadow-sm transition-transform duration-200 ease-in-out dark:bg-slate-900 ${
              theme === 'dark' ? 'translate-x-7' : 'translate-x-1'
            }`}
          />
          <span className="absolute left-2 text-[10px] font-medium text-slate-500 dark:text-slate-300">
            L
          </span>
          <span className="absolute right-2 text-[10px] font-medium text-slate-500 dark:text-slate-300">
            D
          </span>
        </button>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-4 text-xs shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">Data date range</h3>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Data from
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              Jan 6, 2025
            </div>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Data to
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              Jan 13, 2025
            </div>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Records
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              120 videos • 15 creators
            </div>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Transcripts &amp; hashtags
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              890 transcripts • 240 hashtags
            </div>
          </div>
        </div>
      </section>

      <section className="space-y-3 rounded-xl border border-slate-200 bg-white p-4 text-xs shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-semibold">About</h3>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Version
            </div>
            <div className="mt-1 text-slate-800 dark:text-slate-100">
              1.0.0
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className={`h-2 w-2 rounded-full ${healthStatus === 'connected' ? 'bg-emerald-500' : healthStatus === 'checking' ? 'bg-amber-500' : 'bg-red-500'}`} />
            <span className="text-[11px] text-slate-600 dark:text-slate-300">
              Backend status: {healthStatus === 'connected' ? 'Connected' : healthStatus === 'checking' ? 'Checking...' : 'Error'}
            </span>
          </div>
          <div>
            <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Tech stack
            </div>
            <div className="mt-1 flex flex-wrap gap-1">
              {['React', 'Vue 3', 'FastAPI', 'SQLite'].map((t) => (
                <span
                  key={t}
                  className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] text-slate-700 dark:bg-slate-800 dark:text-slate-200"
                >
                  {t}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}

