import { useEffect, useState } from 'react'
import axios from 'axios'

import overviewMock from '../mock/overview.json'
import galleryMock from '../mock/gallery.json'
import analysisMock from '../mock/analysis.json'

// Configure axios base URL for backend API
axios.defaults.baseURL = 'http://localhost:8000'

const MOCK_MODE = false

// ← ADD THIS — attaches JWT token to every axios request automatically
const getAuthHeaders = () => {
  const token = localStorage.getItem('tt_intel_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

function useApiRequest(executor, deps = []) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let active = true
    const run = async () => {
      setLoading(true)
      setError(null)
      try {
        const result = await executor()
        if (!active) return
        setData(result)
      } catch (e) {
        if (!active) return
        setError(e?.message || 'Failed to fetch data')
      } finally {
        if (active) setLoading(false)
      }
    }
    run()
    return () => { active = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  return { data, loading, error }
}

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

export function useOverview() {
  return useApiRequest(async () => {
    if (MOCK_MODE) {
      await delay(600)
      return overviewMock
    }
    const res = await axios.get('/api/overview', {
      headers: getAuthHeaders()   // ← ADD THIS to every call
    })
    return res.data
  }, [])
}

export function useGallery(params) {
  return useApiRequest(async () => {
    if (MOCK_MODE) {
      await delay(600)
      return { ...galleryMock, ...params }
    }
    const search = new URLSearchParams(params).toString()
    const res = await axios.get(`/api/gallery?${search}`, {
      headers: getAuthHeaders()   // ← ADD THIS
    })
    return res.data
  }, [JSON.stringify(params)])
}

export function useTextIntel() {
  return useApiRequest(async () => {
    if (MOCK_MODE) {
      await delay(600)
      const module = await import('../mock/text-intelligence.json')
      return module.default
    }
    const res = await axios.get('/api/text-intelligence', {
      headers: getAuthHeaders()   // ← ADD THIS
    })
    return res.data
  }, [])
}

export function useAnalysis() {
  return useApiRequest(async () => {
    if (MOCK_MODE) {
      await delay(600)
      return analysisMock
    }
    const res = await axios.get('/api/analysis', {
      headers: getAuthHeaders()   // ← ADD THIS
    })
    return res.data
  }, [])
}

export async function exportData(type, fmt, toast) {
  if (MOCK_MODE) {
    if (toast) toast.info('Export available once backend is connected.')
    await delay(600)
    return
  }
  const res = await axios.get(`/api/export/${type}?format=${fmt}`, {
    headers: getAuthHeaders(),    // ← ADD THIS
    responseType: 'blob'
  })
  return res.data
}