import React, { createContext, useContext, useState } from 'react'
import authMock from '../mock/auth.json'
import axios from 'axios'
import { getToken, getUser, isAuthenticated as baseIsAuth, logout as baseLogout, setAuth } from '../hooks/useAuth'

const MOCK_MODE = false

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(getUser())
  const [token, setToken] = useState(getToken())
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const login = async (email, password) => {
    setLoading(true)
    setError(null)
    try {
      if (MOCK_MODE) {
        const payload = {
          ...authMock,
          user: {
            ...authMock.user,
            email
          }
        }
        setAuth(payload.access_token, payload.user)
        setUser(payload.user)
        setToken(payload.access_token)
        return payload
      } else {
        const res = await axios.post('/auth/login', { email, password })
        const data = res.data
        setAuth(data.access_token, data.user)
        setUser(data.user)
        setToken(data.access_token)
        return data
      }
    } catch (e) {
      setError(e?.message || 'Login failed')
      throw e
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    baseLogout()
    setUser(null)
    setToken(null)
  }

  const isAuthenticated = () => baseIsAuth()

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        error,
        login,
        logout: handleLogout,
        isAuthenticated
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuthContext() {
  const ctx = useContext(AuthContext)
  if (!ctx) {
    throw new Error('useAuthContext must be used within AuthProvider')
  }
  return ctx
}

