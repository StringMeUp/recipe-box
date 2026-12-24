import { fireEvent, screen, within } from '@testing-library/react'
import { useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, getRecipes, getTags } from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import Home from './Home.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  getRecipes: vi.fn(),
  getTags: vi.fn(),
}))

function recipe(id, extra = {}) {
  return {
    id,
    title: `Recipe ${id}`,
    description: null,
    cook_minutes: null,
    image_url: null,
    tags: [],
    ...extra,
  }
}

function recipes(from, count) {
  return Array.from({ length: count }, (_, index) => recipe(from + index))
}

// Shows the current address, so a test can check what the filters put there.
function Location() {
  const location = useLocation()
  return <p data-testid="location">{location.pathname + location.search}</p>
}

function renderHome(initialEntry = '/') {
  // With the login provider, as in the app: each card's heart asks who is logged in.
  renderWithAuth(
    <>
      <Home />
      <Location />
    </>,
    { initialEntry },
  )
}

describe('Home', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    getTags.mockResolvedValue([
      { id: 1, name: 'Breakfast' },
      { id: 4, name: 'Dessert' },
    ])
  })

  it('shows a card for each recipe', async () => {
    getRecipes.mockResolvedValue({
      items: [
        recipe(1, {
          title: 'Pancakes',
          description: 'Fluffy',
          cook_minutes: 20,
          tags: ['Breakfast'],
          image_url: 'https://example.com/p.jpg',
        }),
        recipe(2, { title: 'Soup' }),
      ],
      total: 2,
    })

    renderHome()

    const card = (await screen.findByText('Pancakes')).closest('a')
    expect(card).toHaveAttribute('href', '/recipes/1')
    expect(within(card).getByText('Fluffy')).toBeInTheDocument()
    expect(within(card).getByText('20 min')).toBeInTheDocument()
    expect(within(card).getByText('Breakfast')).toBeInTheDocument()
    expect(within(card).getByRole('img', { name: 'Pancakes' })).toBeInTheDocument()
    expect(screen.getByText('Soup').closest('a')).toHaveAttribute('href', '/recipes/2')
    expect(getRecipes).toHaveBeenCalledWith({ tag: '', q: '', limit: 12, offset: 0 })
  })

  it('shows a message when nothing matches', async () => {
    getRecipes.mockResolvedValue({ items: [], total: 0 })

    renderHome()

    expect(await screen.findByText('No recipes found.')).toBeInTheDocument()
  })

  it('shows the error when the request fails', async () => {
    getRecipes.mockRejectedValue(new ApiError(0, 'Could not reach the server.'))

    renderHome()

    expect(await screen.findByText('Could not reach the server.')).toBeInTheDocument()
  })

  it('filters by a tag and puts it in the address', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome()

    fireEvent.click(await screen.findByRole('button', { name: 'Dessert' }))

    await vi.waitFor(() =>
      expect(getRecipes).toHaveBeenLastCalledWith({ tag: 'Dessert', q: '', limit: 12, offset: 0 }),
    )
    expect(screen.getByTestId('location')).toHaveTextContent('/?tag=Dessert')
    expect(screen.getByRole('button', { name: 'Dessert' })).toHaveAttribute('aria-pressed', 'true')
  })

  it('searches on submit and puts the search in the address', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome()

    fireEvent.change(await screen.findByLabelText('Search recipes'), {
      target: { value: ' egg ' },
    })
    expect(getRecipes).toHaveBeenCalledTimes(1)
    fireEvent.click(screen.getByRole('button', { name: 'Search' }))

    await vi.waitFor(() =>
      expect(getRecipes).toHaveBeenLastCalledWith({ tag: '', q: 'egg', limit: 12, offset: 0 }),
    )
    expect(screen.getByTestId('location')).toHaveTextContent('/?q=egg')
  })

  it('uses the filters in the address on start', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })

    renderHome('/?tag=Breakfast&q=egg')

    await screen.findByText('Recipe 1')
    expect(getRecipes).toHaveBeenCalledWith({ tag: 'Breakfast', q: 'egg', limit: 12, offset: 0 })
    expect(screen.getByLabelText('Search recipes')).toHaveValue('egg')
  })

  it('loads more until all recipes are shown', async () => {
    getRecipes
      .mockResolvedValueOnce({ items: recipes(1, 12), total: 14 })
      .mockResolvedValueOnce({ items: recipes(13, 2), total: 14 })
    renderHome('/?tag=Dessert')

    fireEvent.click(await screen.findByRole('button', { name: 'Load more' }))

    expect(await screen.findByText('Recipe 14')).toBeInTheDocument()
    expect(screen.getByText('Recipe 1')).toBeInTheDocument()
    expect(screen.getAllByRole('link')).toHaveLength(14)
    expect(getRecipes).toHaveBeenLastCalledWith({ tag: 'Dessert', q: '', limit: 12, offset: 12 })
    expect(screen.queryByRole('button', { name: 'Load more' })).not.toBeInTheDocument()
  })
})
