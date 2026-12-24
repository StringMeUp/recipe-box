import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createRecipe, getRecipe, getTags, updateRecipe } from '../services/api.js'
import EditRecipe from './EditRecipe.jsx'
import NewRecipe from './NewRecipe.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  createRecipe: vi.fn(),
  getRecipe: vi.fn(),
  getTags: vi.fn(),
  updateRecipe: vi.fn(),
}))

function renderAt(initialEntry) {
  render(
    <MemoryRouter initialEntries={[initialEntry]}>
      <Routes>
        <Route path="/recipes/new" element={<NewRecipe />} />
        <Route path="/recipes/:id/edit" element={<EditRecipe />} />
        <Route path="/recipes/:id" element={<p>Recipe page</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

function type(label, value) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } })
}

const soup = {
  id: 9,
  title: 'Soup',
  description: null,
  image_url: null,
  cook_minutes: null,
  servings: null,
  ingredients: 'Water',
  steps: 'Boil.',
  tags: [],
  is_mine: true,
}

describe('New and edit recipe pages', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    getTags.mockResolvedValue([])
  })

  it('creates a recipe and opens its page', async () => {
    createRecipe.mockResolvedValue({ id: 42 })
    renderAt('/recipes/new')

    type(/^Title/, 'Pancakes')
    type(/^Ingredients/, 'Eggs')
    type(/^Steps/, 'Fry.')
    fireEvent.click(screen.getByRole('button', { name: 'Save' }))

    expect(await screen.findByText('Recipe page')).toBeInTheDocument()
    expect(createRecipe).toHaveBeenCalledOnce()
    expect(createRecipe.mock.calls[0][0].title).toBe('Pancakes')
  })

  it('edits your own recipe and goes back to its page', async () => {
    getRecipe.mockResolvedValue(soup)
    updateRecipe.mockResolvedValue({ ...soup, title: 'Tomato soup' })
    renderAt('/recipes/9/edit')

    expect(await screen.findByLabelText(/^Title/)).toHaveValue('Soup')
    type(/^Title/, 'Tomato soup')
    fireEvent.click(screen.getByRole('button', { name: 'Save' }))

    expect(await screen.findByText('Recipe page')).toBeInTheDocument()
    expect(getRecipe).toHaveBeenCalledWith('9')
    expect(updateRecipe).toHaveBeenCalledExactlyOnceWith(
      '9',
      expect.objectContaining({
        title: 'Tomato soup',
        ingredients: 'Water',
      }),
    )
  })

  it('shows a message instead of the form for a recipe that is not yours', async () => {
    getRecipe.mockResolvedValue({ ...soup, is_mine: false })
    renderAt('/recipes/9/edit')

    expect(await screen.findByText('You can only edit your own recipes.')).toBeInTheDocument()
    expect(screen.queryByLabelText(/^Title/)).not.toBeInTheDocument()
  })
})
