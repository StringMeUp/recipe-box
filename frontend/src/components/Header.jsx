import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { CloseIcon, MenuIcon, PlateIcon } from './Icons.jsx'
import { useAuth } from './useAuth.js'

// NavLink knows whether its page is the current one and passes isActive here,
// so the current page is marked without any state of our own.
function navClass({ isActive }) {
  return `rounded-full px-3 py-2 text-sm font-semibold transition-colors ${
    isActive ? 'bg-brand-light text-brand' : 'text-stone-700 hover:bg-stone-100'
  }`
}

function Header() {
  const { user, loading, logout } = useAuth()
  const navigate = useNavigate()
  // Only matters on a phone: there the links sit behind the menu button.
  const [menuOpen, setMenuOpen] = useState(false)

  function handleLogout() {
    logout()
    navigate('/')
  }

  // Any link or button in the menu closes it, so the next page isn't covered.
  function closeOnChoice(event) {
    if (event.target.closest('a, button')) setMenuOpen(false)
  }

  return (
    <header className="sticky top-0 z-20 border-b border-stone-200/80 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
        <Link to="/" className="flex items-center gap-2 text-lg font-extrabold tracking-tight">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand text-white">
            <PlateIcon className="h-5 w-5" />
          </span>
          Recipe Box
        </Link>
        {!loading && (
          <>
            {/* md:hidden: the menu button exists only below the desktop width. */}
            <button
              type="button"
              onClick={() => setMenuOpen((open) => !open)}
              aria-expanded={menuOpen}
              aria-controls="main-nav"
              aria-label={menuOpen ? 'Close menu' : 'Open menu'}
              className="rounded-full p-2 text-stone-700 hover:bg-stone-100 md:hidden"
            >
              {menuOpen ? <CloseIcon /> : <MenuIcon />}
            </button>
            {/* On a phone a full-width column shown only when open; on desktop always a row. */}
            <nav
              id="main-nav"
              onClick={closeOnChoice}
              className={`${menuOpen ? 'flex' : 'hidden'} w-full flex-col gap-1 pb-2 md:flex md:w-auto md:flex-row md:items-center md:pb-0`}
            >
              {user ? (
                <>
                  <NavLink to="/ask" className={navClass}>
                    Ask
                  </NavLink>
                  <NavLink to="/my-recipes" className={navClass}>
                    My recipes
                  </NavLink>
                  <NavLink to="/favorites" className={navClass}>
                    My favorites
                  </NavLink>
                  <Link to="/recipes/new" className="btn btn-primary md:ml-2">
                    New recipe
                  </Link>
                  <span className="truncate px-3 py-2 text-sm text-stone-500 md:max-w-48">
                    {user.email}
                  </span>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="rounded-full px-3 py-2 text-left text-sm font-semibold text-stone-700 hover:bg-stone-100"
                  >
                    Log out
                  </button>
                </>
              ) : (
                <>
                  <NavLink to="/login" className={navClass}>
                    Log in
                  </NavLink>
                  <Link to="/register" className="btn btn-primary md:ml-2">
                    Register
                  </Link>
                </>
              )}
            </nav>
          </>
        )}
      </div>
    </header>
  )
}

export default Header
