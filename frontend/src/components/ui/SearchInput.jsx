import React, { useEffect, useState } from 'react'
import { X, Search } from 'lucide-react'
import clsx from 'clsx'

export function SearchInput({ value, onChange, placeholder = 'Search…', className }) {
  const [internal, setInternal] = useState(value ?? '')

  useEffect(() => {
    setInternal(value ?? '')
  }, [value])

  useEffect(() => {
    const id = setTimeout(() => {
      onChange?.(internal)
    }, 300)
    return () => clearTimeout(id)
  }, [internal, onChange])

  const clear = () => {
    setInternal('')
    onChange?.('')
  }

  return (
    <div
      className={clsx(
        'relative flex items-center rounded-md border bg-white px-3 py-2 text-sm',
        'border-slate-200 text-slate-900 shadow-sm dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100',
        'focus-within:ring-2 focus-within:ring-primary-500 focus-within:ring-offset-1 dark:focus-within:ring-offset-slate-950',
        'transition-colors duration-200 ease-in-out',
        className
      )}
    >
      <Search className="mr-2 h-4 w-4 flex-shrink-0 text-slate-400" />
      <input
        value={internal}
        onChange={(e) => setInternal(e.target.value)}
        placeholder={placeholder}
        className="flex-1 border-none bg-transparent text-xs outline-none placeholder:text-slate-400"
      />
      {internal && (
        <button
          type="button"
          onClick={clear}
          className="ml-2 rounded-full p-0.5 text-slate-400 transition-colors duration-200 ease-in-out hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-slate-800"
        >
          <X className="h-3 w-3" />
        </button>
      )}
    </div>
  )
}

