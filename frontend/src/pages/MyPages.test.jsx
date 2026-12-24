import { fireEvent, screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { getMe, getRecipes, getTags, getToken, setFavorite } from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import MyFavorites from './MyFavorites.jsx'
import MyRecipes from './MyRecipes.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  getMe: vi.fn(),
  getRecipes: vi.fn(),
  getTags: vi.fn(),
  getToken: vi.fn(),
  setFavorite: vi.fn(),
}))

function renderAt(initialEntry) {
  renderWithAuth(
    <Routes>
      <Route path="/my-recipes" element={<MyRecipes />} />
      <Route path="/favorites" element={<MyFavorites />} />
      <Route path="/recipes/:id" element={<p>Recipe page</p>} />
    </Routes>,
    { initialEntry },
  )
}

const soup = {
  id: 3,
  title: 'Soup',
  description: null,
  cook_minutes: null,
  image_url: null,
  tags: [],
  is_favorite: false,
}

describe('My recipes and My favorites', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    getToken.mockReturnValue('abc')
    getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    getTags.mockResolvedValue([])
  })

  it('My recipes asks for your recipes and says when there are none', async () => {
    getRecipes.mockResolvedValue({ items: [], total: 0 })
    renderAt('/my-recipes')

    expect(screen.getByRole('heading', { name: 'My recipes' })).toBeInTheDocument()
    expect(await screen.findByText(/You haven't written a recipe yet/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'New recipe' })).toHaveAttribute('href', '/recipes/new')
    expect(getRecipes).toHaveBeenCalledWith(expect.objectContaining({ mine: true, offset: 0 }))
  })

  it('My favorites asks for your favorites and says when there are none', async () => {
    getRecipes.mockResolvedValue({ items: [], total: 0 })
    renderAt('/favorites')

    expect(screen.getByRole('heading', { name: 'My favorites' })).toBeInTheDocument()
    expect(await screen.findByText('No favorites yet.')).toBeInTheDocument()
    expect(getRecipes).toHaveBeenCalledWith(expect.objectContaining({ favorites: true }))
    expect(getRecipes.mock.calls[0][0].mine).toBeUndefined()
  })

  it("a card's heart saves the favorite without opening the recipe", async () => {
    getRecipes.mockResolvedValue({ items: [soup], total: 1 })
    setFavorite.mockResolvedValue({ ...soup, is_favorite: true })
    renderAt('/my-recipes')

    const heart = await screen.findByRole('button', { name: 'Add to favorites' })
    await vi.waitFor(() => expect(heart).toBeEnabled())
    fireEvent.click(heart)

    expect(await screen.findByRole('button', { name: 'Remove from favorites' })).toBeInTheDocument()
    expect(setFavorite).toHaveBeenCalledExactlyOnceWith(3, true)
    expect(screen.queryByText('Recipe page')).not.toBeInTheDocument()
    expect(screen.getByText('Soup')).toBeInTheDocument()
  })
})
