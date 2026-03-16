const TOKEN_KEY = 'tt_intel_token'
const USER_KEY = 'tt_intel_user'

export function getToken() {
  return window.localStorage.getItem(TOKEN_KEY)
}

export function getUser() {
  const raw = window.localStorage.getItem(USER_KEY)
  if (!raw) return null
  try {
    return JSON.parse(raw)
  } catch {
    return null
  }
}

export function hasRole(role) {
  const user = getUser()
  if (!user || !user.role) return false
  if (Array.isArray(role)) {
    return role.includes(user.role)
  }
  return user.role === role
}

export function isAuthenticated() {
  const token = getToken()
  return Boolean(token)
}

export function logout() {
  window.localStorage.removeItem(TOKEN_KEY)
  window.localStorage.removeItem(USER_KEY)
  window.location.href = '/login'
}

export function setAuth(token, user) {
  if (token) {
    window.localStorage.setItem(TOKEN_KEY, token)
  }
  if (user) {
    window.localStorage.setItem(USER_KEY, JSON.stringify(user))
  }
}

