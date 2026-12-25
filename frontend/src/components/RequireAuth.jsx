import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from './useAuth.js'

// Wraps a page that needs a login. A visitor goes to /login, which remembers this page.
function RequireAuth({ children }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) return <p className="p-4 text-stone-500">Loading…</p>
  if (!user) {
    return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  }
  return children
}

export default RequireAuth
