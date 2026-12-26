import { fireEvent, screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, ask, getMe, getToken } from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import { answerParts, listTitle } from '../components/askAnswer.js'
import Ask from './Ask.jsx'

vi.mock('../services/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  ask: vi.fn(),
  getMe: vi.fn(),
  getToken: vi.fn(),
}))

function recipe(id, title) {
  return {
    id,
    title,
    description: null,
    cook_minutes: null,
    image_url: null,
    tags: [],
    is_favorite: false,
  }
}

const stew = recipe(7, 'Bean stew')
const soup = recipe(3, 'Pumpkin soup')

function renderAsk() {
  renderWithAuth(
    <Routes>
      <Route path="/" element={<Ask />} />
      <Route path="/recipes/:id" element={<p>Recipe page</p>} />
    </Routes>,
  )
}

function askQuestion(text) {
  fireEvent.change(screen.getByLabelText('Your question'), { target: { value: text } })
  fireEvent.click(screen.getByRole('button', { name: 'Ask' }))
}

describe('Ask page', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    getToken.mockReturnValue('abc')
    getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
  })

  it('asks an example question at once and puts it in the box', async () => {
    ask.mockResolvedValue({ answer: 'Try the stew [1].', sources: [stew] })
    renderAsk()

    fireEvent.click(screen.getByRole('button', { name: 'Something sweet without an oven' }))

    expect(ask).toHaveBeenCalledExactlyOnceWith('Something sweet without an oven')
    expect(screen.getByLabelText('Your question')).toHaveValue('Something sweet without an oven')
    expect(await screen.findByRole('link', { name: '[1]' })).toHaveAttribute('href', '/recipes/7')
  })

  it('shows a loading state, then the answer with linked citations and the sources', async () => {
    let answer
    ask.mockReturnValue(new Promise((resolve) => (answer = resolve)))
    renderAsk()

    askQuestion('  something warm  ')

    expect(ask).toHaveBeenCalledWith('something warm')
    expect(screen.getByRole('button', { name: 'Thinking…' })).toBeDisabled()

    answer({ answer: 'Try the **stew** [1] or the soup [2].', sources: [stew, soup] })

    expect(await screen.findByRole('heading', { name: 'Sources' })).toBeInTheDocument()
    expect(screen.getByText(/Try the stew/)).toBeInTheDocument()
    expect(screen.queryByText(/\*\*/)).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: '[1]' })).toHaveAttribute('href', '/recipes/7')
    expect(screen.getByRole('link', { name: '[2]' })).toHaveAttribute('href', '/recipes/3')
    expect(screen.getByLabelText('Recipe 1')).toBeInTheDocument()
    expect(screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent)).toEqual([
      'Sources',
      'Bean stew',
      'Pumpkin soup',
    ])
    expect(screen.getByRole('button', { name: 'Ask' })).toBeEnabled()
  })

  it('calls the recipes "Closest recipes" when the answer cites none', async () => {
    ask.mockResolvedValue({ answer: 'I found no matching recipe.', sources: [stew] })
    renderAsk()

    askQuestion('vegetarian lentils')

    expect(await screen.findByRole('heading', { name: 'Closest recipes' })).toBeInTheDocument()
    expect(screen.getByText('I found no matching recipe.')).toBeInTheDocument()
  })

  it('shows keyword recipes and a note when the AI answer is not available', async () => {
    ask.mockResolvedValue({ answer: null, sources: [soup] })
    renderAsk()

    askQuestion('pumpkin')

    expect(
      await screen.findByRole('heading', { name: 'Recipes matching your words' }),
    ).toBeInTheDocument()
    expect(screen.getByText(/AI answer isn't available right now/)).toBeInTheDocument()
    expect(screen.getByText('Pumpkin soup')).toBeInTheDocument()
  })

  it('says so when nothing is found at all', async () => {
    ask.mockResolvedValue({ answer: null, sources: [] })
    renderAsk()

    askQuestion('what can I')

    expect(await screen.findByText('No recipes found.')).toBeInTheDocument()
  })

  it('shows an answer without sources and no list', async () => {
    ask.mockResolvedValue({ answer: 'I found no matching recipe.', sources: [] })
    renderAsk()

    askQuestion('fix my car')

    expect(await screen.findByText('I found no matching recipe.')).toBeInTheDocument()
    expect(screen.queryByRole('heading', { level: 2 })).not.toBeInTheDocument()
  })

  it('shows an API error in place', async () => {
    ask.mockRejectedValue(new ApiError(0, 'Could not reach the server.'))
    renderAsk()

    askQuestion('something warm')

    expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server.')
  })

  it('shows the rate limit message after too many questions', async () => {
    const message = "You've asked a lot of questions. Please try again later."
    ask.mockRejectedValue(new ApiError(429, message))
    renderAsk()

    askQuestion('something warm')

    expect(await screen.findByRole('alert')).toHaveTextContent(message)
  })

  it('checks the length before sending', () => {
    renderAsk()

    askQuestion('  ab ')

    expect(screen.getByRole('alert')).toHaveTextContent('Ask a question of 3 to 300 characters.')
    expect(ask).not.toHaveBeenCalled()
  })
})

describe('answerParts and listTitle', () => {
  it('links only numbers that have a recipe', () => {
    expect(answerParts('A [1], B [3].', [stew])).toEqual([
      { text: 'A ' },
      { n: 1, id: 7 },
      { text: ', B ' },
      { text: '[3]' },
      { text: '.' },
    ])
  })

  it('removes ** and __', () => {
    expect(answerParts('**Bold** and __this__', [])).toEqual([{ text: 'Bold and this' }])
  })

  it('names the list by the citations', () => {
    expect(listTitle('See [1].', [stew])).toBe('Sources')
    expect(listTitle('See [4].', [stew])).toBe('Closest recipes')
    expect(listTitle('Nothing fits.', [stew])).toBe('Closest recipes')
    expect(listTitle(null, [stew])).toBe('Recipes matching your words')
  })
})
