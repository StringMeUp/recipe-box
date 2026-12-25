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
    <header className="flex flex-wrap items-center justify-between gap-2 border-b border-gray-200 px-4 py-3">
      <Link to="/" className="text-lg font-semibold">
        Recipe Box
      </Link>
      {!loading && (
        <nav className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
          {user ? (
            <>
              <Link to="/ask" className="text-blue-600 hover:underline">
                Ask
              </Link>
              <Link to="/recipes/new" className="text-blue-600 hover:underline">
                New recipe
              </Link>
              <Link to="/my-recipes" className="text-blue-600 hover:underline">
                My recipes
              </Link>
              <Link to="/favorites" className="text-blue-600 hover:underline">
                My favorites
              </Link>
              {/* Hidden on a phone, where the links need the room. */}
              <span className="hidden text-gray-600 sm:inline">{user.email}</span>
              <button
                type="button"
                onClick={handleLogout}
                className="text-blue-600 hover:underline"
              >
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
