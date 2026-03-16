import React from 'react'
import { ChevronDown, Loader2 } from 'lucide-react'
import { Menu, Transition } from '@headlessui/react'
import clsx from 'clsx'
import { hasRole } from '../../hooks/useAuth'
import { useToast } from './ToastContext'

export function ExportButton({ onExport, loading }) {
  const toast = useToast()

  if (!hasRole(['admin', 'analyst'])) {
    return null
  }

  const handleClick = async (format) => {
    if (!onExport) return
    try {
      await onExport(format)
      toast.success('Export started')
    } catch (e) {
      toast.error(e?.message || 'Failed to export')
    }
  }

  return (
    <Menu as="div" className="relative inline-block text-left">
      <Menu.Button
        className="inline-flex items-center rounded-md bg-primary-600 px-3 py-2 text-xs font-medium text-white shadow-sm transition-colors duration-200 ease-in-out hover:bg-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 dark:focus:ring-offset-slate-900"
      >
        {loading && <Loader2 className="mr-1 h-3 w-3 animate-spin" />}
        <span>Export</span>
        <ChevronDown className="ml-1 h-3 w-3" />
      </Menu.Button>
      <Transition
        enter="transition ease-out duration-100"
        enterFrom="transform opacity-0 scale-95"
        enterTo="transform opacity-100 scale-100"
        leave="transition ease-in duration-75"
        leaveFrom="transform opacity-100 scale-100"
        leaveTo="transform opacity-0 scale-95"
      >
        <Menu.Items className="absolute right-0 z-10 mt-1 w-32 origin-top-right rounded-md border border-slate-200 bg-white text-xs shadow-lg ring-1 ring-black ring-opacity-5 focus:outline-none dark:border-slate-700 dark:bg-slate-900">
          {['csv', 'excel', 'pdf'].map((fmt) => (
            <Menu.Item key={fmt}>
              {({ active }) => (
                <button
                  type="button"
                  onClick={() => handleClick(fmt)}
                  className={clsx(
                    'block w-full px-3 py-1.5 text-left capitalize',
                    active
                      ? 'bg-slate-100 text-slate-900 dark:bg-slate-800 dark:text-slate-100'
                      : 'text-slate-700 dark:text-slate-200'
                  )}
                >
                  {fmt}
                </button>
              )}
            </Menu.Item>
          ))}
        </Menu.Items>
      </Transition>
    </Menu>
  )
}

