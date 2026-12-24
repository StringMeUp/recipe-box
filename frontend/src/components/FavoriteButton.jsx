import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { setFavorite } from '../services/api.js'
import { useAuth } from './useAuth.js'

// The heart. onChange(recipe) gets the recipe the server sent back, so the
// heart only fills once the server has saved it.
function FavoriteButton({ recipe, onChange, className = '' }) {
  const { user, loading } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [sending, setSending] = useState(false)

  async function handleClick() {
    if (!user) {
      // Like RequireAuth: the login page comes back here afterwards.
      navigate('/login', { state: { from: location.pathname + location.search } })
      return
    }
    setSending(true)
    try {
      onChange(await setFavorite(recipe.id, !recipe.is_favorite))
    } catch {
      // The heart stays as it was; a 401 already sends the user to log in.
    } finally {
      setSending(false)
    }
  }

  return (
    <button
      type="button"
      onClick={handleClick}
      disabled={loading || sending}
      aria-label={recipe.is_favorite ? 'Remove from favorites' : 'Add to favorites'}
      aria-pressed={recipe.is_favorite}
      className={`flex h-9 w-9 items-center justify-center rounded-full bg-white/90 text-xl leading-none text-red-600 shadow hover:bg-white disabled:opacity-60 ${className}`}
    >
      {recipe.is_favorite ? '♥' : '♡'}
    </button>
  )
}

export default FavoriteButton
