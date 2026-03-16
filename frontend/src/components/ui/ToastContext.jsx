import React, { createContext, useCallback, useContext, useState, useEffect } from 'react'
import clsx from 'clsx'

const ToastContext = createContext(null)

let idCounter = 0

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([])

  const remove = useCallback((id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id))
  }, [])

  const push = useCallback((type, message) => {
    const id = ++idCounter
    setToasts((prev) => [...prev, { id, type, message }])
    setTimeout(() => remove(id), 4000)
  }, [remove])

  const api = {
    success: (msg) => push('success', msg),
    error: (msg) => push('error', msg),
    info: (msg) => push('info', msg),
    warning: (msg) => push('warning', msg)
  }

  return (
    <ToastContext.Provider value={api}>
      {children}
      <div className="pointer-events-none fixed right-4 top-4 z-50 space-y-2">
        {toasts.map((toast) => (
          <Toast key={toast.id} type={toast.type} message={toast.message} />
        ))}
      </div>
    </ToastContext.Provider>
  )
}

function Toast({ type, message }) {
  const colors = {
    success: 'border-emerald-500 bg-emerald-50 text-emerald-800 dark:border-emerald-400/80 dark:bg-emerald-950/50 dark:text-emerald-100',
    error: 'border-rose-500 bg-rose-50 text-rose-800 dark:border-rose-400/80 dark:bg-rose-950/50 dark:text-rose-100',
    info: 'border-sky-500 bg-sky-50 text-sky-800 dark:border-sky-400/80 dark:bg-sky-950/50 dark:text-sky-100',
    warning: 'border-amber-500 bg-amber-50 text-amber-800 dark:border-amber-400/80 dark:bg-amber-950/50 dark:text-amber-100'
  }

  return (
    <div
      className={clsx(
        'pointer-events-auto flex max-w-sm items-center gap-2 rounded-lg border px-3 py-2 text-sm shadow-lg',
        'transform transition-transform duration-200 ease-out',
        colors[type] || colors.info
      )}
    >
      <span className="flex-1">{message}</span>
    </div>
  )
}

export function useToast() {
  const ctx = useContext(ToastContext)
  if (!ctx) {
    throw new Error('useToast must be used within ToastProvider')
  }
  return ctx
}

