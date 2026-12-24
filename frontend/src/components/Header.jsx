import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from './useAuth.js'

function Header() {
  const { user, loading, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/')
  }

  return (
    <header className="flex items-center justify-between border-b border-gray-200 px-4 py-3">
      <Link to="/" className="text-lg font-semibold">
        Recipe Box
      </Link>
      {!loading && (
        <nav className="flex items-center gap-4 text-sm">
          {user ? (
            <>
              <span className="text-gray-600">{user.email}</span>
              <button type="button" onClick={handleLogout} className="text-blue-600 hover:underline">
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-blue-600 hover:underline">
                Log in
              </Link>
              <Link to="/register" className="text-blue-600 hover:underline">
                Register
              </Link>
            </>
          )}
        </nav>
      )}
    </header>
  )
}

export default Header
