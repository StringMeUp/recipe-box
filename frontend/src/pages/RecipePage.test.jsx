import { fireEvent, screen, within } from '@testing-library/react'
import { Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, deleteRecipe, getMe, getRecipe, getToken, setFavorite } from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import RecipePage from './RecipePage.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  deleteRecipe: vi.fn(),
  getMe: vi.fn(),
  getRecipe: vi.fn(),
  getToken: vi.fn(),
  setFavorite: vi.fn(),
}))

function LoginPage() {
  const location = useLocation()
  return <p>Login page, back to {location.state?.from}</p>
}

// state is what the card's link carries, such as { from: '/?tag=Dessert' }.
function renderPage(id, state) {
  renderWithAuth(
    <Routes>
      <Route path="/recipes/:id" element={<RecipePage />} />
      <Route path="/my-recipes" element={<p>My recipes page</p>} />
      <Route path="/login" element={<LoginPage />} />
    </Routes>,
    { initialEntry: { pathname: `/recipes/${id}`, state } },
  )
}

function recipe(extra = {}) {
  return {
    id: 7,
    title: 'Pancakes',
    description: null,
    ingredients: '2 eggs',
    steps: 'Mix.',
    cook_minutes: null,
    servings: null,
    image_url: null,
    video_url: null,
    source_url: null,
    tags: [],
    is_mine: false,
    is_favorite: false,
    ...extra,
  }
}

function logIn() {
  getToken.mockReturnValue('abc')
  getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
}

describe('RecipePage', () => {
  beforeEach(() => vi.resetAllMocks())

  it('shows the recipe with its ingredients and steps', async () => {
    getRecipe.mockResolvedValue({
      id: 7,
      title: 'Pancakes',
      description: 'Fluffy and quick',
      ingredients: '2 eggs\n\n200 g flour\n',
      steps: 'Mix everything.\nFry in a pan.',
      cook_minutes: 20,
      servings: 4,
      image_url: null,
      tags: ['Breakfast'],
    })

    renderPage(7)

    expect(await screen.findByRole('heading', { name: 'Pancakes' })).toBeInTheDocument()
    expect(getRecipe).toHaveBeenCalledWith('7')
    expect(screen.getByText('Fluffy and quick')).toBeInTheDocument()
    expect(screen.getByText('20 min')).toBeInTheDocument()
    expect(screen.getByText('4 servings')).toBeInTheDocument()
    expect(screen.getByText('Breakfast')).toBeInTheDocument()

    const ingredients = screen.getByRole('heading', { name: 'Ingredients' }).nextElementSibling
    expect(
      within(ingredients)
        .getAllByRole('listitem')
        .map((li) => li.textContent),
    ).toEqual(['2 eggs', '200 g flour'])
    const steps = screen.getByRole('heading', { name: 'Steps' }).nextElementSibling
    expect(steps.tagName).toBe('OL')
    expect(
      within(steps)
        .getAllByRole('listitem')
        .map((li) => li.textContent),
    ).toEqual(['Mix everything.', 'Fry in a pan.'])
  })

  it('goes back to the list it was opened from, with its filters', async () => {
    getRecipe.mockResolvedValue(recipe())

    renderPage(7, { from: '/?tag=Dessert&q=cake' })

    expect(await screen.findByRole('link', { name: 'Back to recipes' })).toHaveAttribute(
      'href',
      '/?tag=Dessert&q=cake',
    )
  })

  it('goes back to all recipes when it was opened directly', async () => {
    getRecipe.mockResolvedValue(recipe())

    renderPage(7)

    expect(await screen.findByRole('link', { name: 'Back to recipes' })).toHaveAttribute(
      'href',
      '/',
    )
  })

  it('says so when the recipe does not exist', async () => {
    getRecipe.mockRejectedValue(new ApiError(404, 'Recipe not found.'))

    renderPage(999)

    expect(await screen.findByText('Recipe not found')).toBeInTheDocument()
  })

  it('shows other errors as they are', async () => {
    getRecipe.mockRejectedValue(new ApiError(0, 'Could not reach the server.'))

    renderPage(1)

    expect(await screen.findByText('Could not reach the server.')).toBeInTheDocument()
  })

  it('hides Edit and Delete on a recipe that is not yours', async () => {
    logIn()
    getRecipe.mockResolvedValue(recipe({ is_mine: false }))

    renderPage(7)

    expect(await screen.findByRole('heading', { name: 'Pancakes' })).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Edit' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Delete' })).not.toBeInTheDocument()
  })

  it('deletes your own recipe only after Yes, and then shows My recipes', async () => {
    logIn()
    getRecipe.mockResolvedValue(recipe({ is_mine: true }))
    deleteRecipe.mockResolvedValue(null)

    renderPage(7)

    expect(await screen.findByRole('link', { name: 'Edit' })).toHaveAttribute(
      'href',
      '/recipes/7/edit',
    )
    fireEvent.click(screen.getByRole('button', { name: 'Delete' }))
    expect(screen.getByText('Delete this recipe?')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(deleteRecipe).not.toHaveBeenCalled()

    fireEvent.click(screen.getByRole('button', { name: 'Delete' }))
    fireEvent.click(screen.getByRole('button', { name: 'Yes, delete' }))

    expect(await screen.findByText('My recipes page')).toBeInTheDocument()
    expect(deleteRecipe).toHaveBeenCalledExactlyOnceWith(7)
  })

  it('shows a failed delete and stays on the recipe', async () => {
    logIn()
    getRecipe.mockResolvedValue(recipe({ is_mine: true }))
    deleteRecipe.mockRejectedValue(new ApiError(0, 'Could not reach the server.'))

    renderPage(7)
    fireEvent.click(await screen.findByRole('button', { name: 'Delete' }))
    fireEvent.click(screen.getByRole('button', { name: 'Yes, delete' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server.')
    expect(screen.getByRole('heading', { name: 'Pancakes' })).toBeInTheDocument()
  })

  it('sends the opposite of is_favorite and shows the answer', async () => {
    logIn()
    getRecipe.mockResolvedValue(recipe({ is_favorite: false }))
    setFavorite.mockResolvedValue(recipe({ is_favorite: true }))

    renderPage(7)
    const heart = await screen.findByRole('button', { name: 'Add to favorites' })
    await vi.waitFor(() => expect(heart).toBeEnabled())
    fireEvent.click(heart)

    expect(await screen.findByRole('button', { name: 'Remove from favorites' })).toHaveAttribute(
      'aria-pressed',
      'true',
    )
    expect(setFavorite).toHaveBeenCalledExactlyOnceWith(7, true)
  })

  it('sends a visitor who clicks the heart to the login page', async () => {
    getToken.mockReturnValue(null)
    getRecipe.mockResolvedValue(recipe())

    renderPage(7)
    fireEvent.click(await screen.findByRole('button', { name: 'Add to favorites' }))

    expect(screen.getByText('Login page, back to /recipes/7')).toBeInTheDocument()
    expect(setFavorite).not.toHaveBeenCalled()
  })

  it('puts the video right under the title, above the photo, and links to the original', async () => {
    getRecipe.mockResolvedValue(
      recipe({
        image_url: 'https://example.com/sushi.jpg',
        video_url: 'https://www.youtube.com/watch?v=4aZr5hZXP_s',
        source_url: 'https://example.com/pancakes',
      }),
    )
    renderPage(7)

    const video = await screen.findByTitle('Video: Pancakes')
    expect(video).toHaveAttribute('src', 'https://www.youtube-nocookie.com/embed/4aZr5hZXP_s')
    // Page order: title, then video, then photo.
    const title = screen.getByRole('heading', { name: 'Pancakes', level: 1 })
    const photo = screen.getByRole('img', { name: 'Pancakes' })
    expect(title.compareDocumentPosition(video) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    expect(video.compareDocumentPosition(photo) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    // The link and the heart are in the recipe's info card.
    const about = screen.getByRole('region', { name: 'About this recipe' })
    const link = within(about).getByRole('link', { name: 'View original recipe' })
    expect(link).toHaveAttribute('href', 'https://example.com/pancakes')
    expect(link).toHaveAttribute('target', '_blank')
    expect(link).toHaveAttribute('rel', 'noopener noreferrer')
    expect(within(about).getByRole('button', { name: 'Add to favorites' })).toBeInTheDocument()
  })

  it('shows no video and no source link when the recipe has none', async () => {
    getRecipe.mockResolvedValue(recipe())
    renderPage(7)

    await screen.findByRole('heading', { name: 'Pancakes' })
    expect(document.querySelector('iframe')).toBeNull()
    expect(screen.queryByRole('link', { name: 'View original recipe' })).not.toBeInTheDocument()
  })

  it('shows no player without a video, and the photo once, below the recipe\'s bar', async () => {
    getRecipe.mockResolvedValue(recipe({ image_url: 'https://example.com/p.jpg' }))
    renderPage(7)

    await screen.findByRole('heading', { name: 'Pancakes', level: 1 })
    expect(document.querySelector('iframe')).toBeNull()
    const photos = screen.getAllByRole('img', { name: 'Pancakes' })
    expect(photos).toHaveLength(1)
    const about = screen.getByRole('region', { name: 'About this recipe' })
    expect(about.compareDocumentPosition(photos[0]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })
})
