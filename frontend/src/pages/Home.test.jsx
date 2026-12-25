import { act, fireEvent, screen, within } from '@testing-library/react'
import { Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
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

// Shows the current address, so a test can check what the filters put there,
// and a back button, so a test can check what went into the history.
function Location() {
  const location = useLocation()
  const navigate = useNavigate()
  return (
    <>
      <p data-testid="location">{location.pathname + location.search}</p>
      <button type="button" onClick={() => navigate(-1)}>
        Test back
      </button>
    </>
  )
}

// Stands in for the recipe page: shows the list the card said it came from.
function FromState() {
  return <p>Opened from {useLocation().state?.from}</p>
}

function typeSearch(text) {
  fireEvent.change(screen.getByLabelText('Search recipes'), { target: { value: text } })
}

// The search box waits 300 ms after the last key. Fake timers let a test move
// the clock by hand; act() lets React finish the re-render that follows.
function wait(ms) {
  act(() => vi.advanceTimersByTime(ms))
}

function lastQuery() {
  return getRecipes.mock.lastCall[0]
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
  afterEach(() => {
    vi.useRealTimers()
  })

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

  it('searches 300 ms after the last key and puts the search in the address', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome()
    await screen.findByText('Recipe 1')
    vi.useFakeTimers()

    typeSearch('eg')
    wait(200)
    typeSearch(' egg ')
    wait(299)
    expect(getRecipes).toHaveBeenCalledTimes(1)

    wait(1)
    expect(getRecipes).toHaveBeenCalledTimes(2)
    expect(lastQuery()).toEqual({ tag: '', q: 'egg', limit: 12, offset: 0 })
    expect(screen.getByTestId('location')).toHaveTextContent('/?q=egg')
    expect(screen.getByLabelText('Search recipes')).toHaveValue(' egg ')
  })

  it('searches at once on Enter', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome()
    await screen.findByText('Recipe 1')
    vi.useFakeTimers()

    typeSearch('egg')
    fireEvent.submit(screen.getByRole('search'))

    expect(lastQuery()).toEqual({ tag: '', q: 'egg', limit: 12, offset: 0 })
    wait(300)
    expect(getRecipes).toHaveBeenCalledTimes(2)
  })

  it('shows every recipe again when the box is emptied, without Enter', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome('/?tag=Dessert&q=egg')
    await screen.findByText('Recipe 1')
    vi.useFakeTimers()

    typeSearch('')
    wait(300)

    expect(lastQuery()).toEqual({ tag: 'Dessert', q: '', limit: 12, offset: 0 })
    expect(screen.getByTestId('location')).toHaveTextContent(/^\/\?tag=Dessert$/)
  })

  it('empties the box at once with the clear button', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome('/?q=egg')
    await screen.findByText('Recipe 1')

    fireEvent.click(screen.getByRole('button', { name: 'Clear search' }))

    expect(screen.getByLabelText('Search recipes')).toHaveValue('')
    expect(lastQuery()).toEqual({ tag: '', q: '', limit: 12, offset: 0 })
    expect(screen.getByTestId('location')).toHaveTextContent(/^\/$/)
    expect(screen.queryByRole('button', { name: 'Clear search' })).not.toBeInTheDocument()
  })

  it('adds one history entry for a search, however many keys it took', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome()
    await screen.findByText('Recipe 1')
    vi.useFakeTimers()

    typeSearch('e')
    wait(300)
    typeSearch('eg')
    wait(300)
    typeSearch('egg')
    wait(300)
    expect(screen.getByTestId('location')).toHaveTextContent('/?q=egg')

    fireEvent.click(screen.getByRole('button', { name: 'Test back' }))

    expect(screen.getByTestId('location')).toHaveTextContent(/^\/$/)
    expect(screen.getByLabelText('Search recipes')).toHaveValue('')
  })

  it('marks only the cards whose recipe has a YouTube video', async () => {
    getRecipes.mockResolvedValue({
      items: [
        recipe(1, { title: 'Sushi', video_url: 'https://www.youtube.com/watch?v=ub68OxEypaY' }),
        recipe(2, { title: 'Soup' }),
      ],
      total: 2,
    })

    renderHome()

    const withVideo = (await screen.findByText('Sushi')).closest('a')
    expect(within(withVideo).getByText('Video')).toBeInTheDocument()
    expect(within(screen.getByText('Soup').closest('a')).queryByText('Video')).not.toBeInTheDocument()
  })

  it('shows placeholder cards while loading, then the count', async () => {
    let answer
    getRecipes.mockReturnValue(new Promise((resolve) => (answer = resolve)))
    renderHome()

    expect(screen.getByRole('status', { name: 'Loading recipes' })).toBeInTheDocument()

    await act(async () => answer({ items: [recipe(1), recipe(2)], total: 30 }))

    expect(screen.queryByRole('status', { name: 'Loading recipes' })).not.toBeInTheDocument()
    expect(screen.getByText('30 recipes')).toBeInTheDocument()
  })

  it('says "1 recipe" for a single one', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderHome()

    expect(await screen.findByText('1 recipe')).toBeInTheDocument()
  })

  it('offers to clear the filters when nothing matches them', async () => {
    getRecipes.mockResolvedValue({ items: [], total: 0 })
    renderHome('/?tag=Dessert&q=cake')

    expect(await screen.findByText('No recipes match your filters.')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Clear filters' }))

    expect(await screen.findByText('No recipes found.')).toBeInTheDocument()
    expect(lastQuery()).toEqual({ tag: '', q: '', limit: 12, offset: 0 })
    expect(screen.getByTestId('location')).toHaveTextContent(/^\/$/)
    expect(screen.getByLabelText('Search recipes')).toHaveValue('')
  })

  it('lets a card open the recipe page with the list it came from', async () => {
    getRecipes.mockResolvedValue({ items: [recipe(1)], total: 1 })
    renderWithAuth(
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/recipes/:id" element={<FromState />} />
      </Routes>,
      { initialEntry: '/?tag=Dessert&q=cake' },
    )

    fireEvent.click(await screen.findByText('Recipe 1'))

    expect(screen.getByText('Opened from /?tag=Dessert&q=cake')).toBeInTheDocument()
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
