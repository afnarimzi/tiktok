import React from 'react'
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate
} from 'react-router-dom'
import { ThemeProvider } from './context/ThemeContext'
import { AuthProvider, useAuthContext } from './context/AuthContext'
import { ToastProvider } from './components/ui/ToastContext'
import { Layout } from './components/layout/Layout'
import Login from './pages/Login'

const Overview = React.lazy(() => import('./pages/Overview'))
const Gallery = React.lazy(() => import('./pages/Gallery'))
const TextIntelligence = React.lazy(() => import('./pages/TextIntelligence'))
const Analysis = React.lazy(() => import('./pages/Analysis'))
const Settings = React.lazy(() => import('./pages/Settings'))

function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuthContext()
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />
  }
  return children
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <ToastProvider>
          <BrowserRouter>
            <React.Suspense fallback={null}>
              <Routes>
                <Route path="/login" element={<Login />} />
                <Route
                  path="/"
                  element={<Navigate to="/overview" replace />}
                />
                <Route
                  element={
                    <ProtectedRoute>
                      <Layout />
                    </ProtectedRoute>
                  }
                >
                  <Route path="/overview" element={<Overview />} />
                  <Route path="/gallery" element={<Gallery />} />
                  <Route
                    path="/text-intelligence"
                    element={<TextIntelligence />}
                  />
                  <Route path="/analysis" element={<Analysis />} />
                  <Route path="/settings" element={<Settings />} />
                </Route>
              </Routes>
            </React.Suspense>
          </BrowserRouter>
        </ToastProvider>
      </AuthProvider>
    </ThemeProvider>
  )
}

