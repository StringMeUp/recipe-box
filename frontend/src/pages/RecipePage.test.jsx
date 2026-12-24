import { render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, getRecipe } from '../services/api.js'
import RecipePage from './RecipePage.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  getRecipe: vi.fn(),
}))

function renderPage(id) {
  render(
    <MemoryRouter initialEntries={[`/recipes/${id}`]}>
      <Routes>
        <Route path="/recipes/:id" element={<RecipePage />} />
      </Routes>
    </MemoryRouter>,
  )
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
    expect(within(ingredients).getAllByRole('listitem').map((li) => li.textContent)).toEqual([
      '2 eggs',
      '200 g flour',
    ])
    const steps = screen.getByRole('heading', { name: 'Steps' }).nextElementSibling
    expect(steps.tagName).toBe('OL')
    expect(within(steps).getAllByRole('listitem').map((li) => li.textContent)).toEqual([
      'Mix everything.',
      'Fry in a pan.',
    ])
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
})
