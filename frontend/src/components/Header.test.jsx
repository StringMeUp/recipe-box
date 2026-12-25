import { act, fireEvent, screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as api from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import Header from './Header.jsx'

vi.mock('../services/api.js')

function renderHeader(initialEntry = '/') {
  renderWithAuth(
    <>
      <Header />
      <Routes>
        <Route path="/" element={<p>Home page</p>} />
        <Route path="/login" element={<p>Login page</p>} />
        <Route path="/other" element={<p>Other page</p>} />
      </Routes>
    </>,
    { initialEntry },
  )
}

describe('Header', () => {
  beforeEach(() => {
    vi.resetAllMocks()
  })

  it('shows log in and register links to a visitor', () => {
    api.getToken.mockReturnValue(null)
    renderHeader()

    expect(screen.getByRole('link', { name: 'Log in' })).toHaveAttribute('href', '/login')
    expect(screen.getByRole('link', { name: 'Register' })).toHaveAttribute('href', '/register')
    expect(screen.queryByRole('button', { name: 'Log out' })).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'My recipes' })).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Ask' })).not.toBeInTheDocument()
  })

  it('shows the email of a logged-in user, and log out returns to a visitor', async () => {
    api.getToken.mockReturnValue('abc')
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    renderHeader('/other')

    expect(await screen.findByText('ana@example.com')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Ask' })).toHaveAttribute('href', '/ask')
    expect(screen.getByRole('link', { name: 'New recipe' })).toHaveAttribute('href', '/recipes/new')
    expect(screen.getByRole('link', { name: 'My recipes' })).toHaveAttribute('href', '/my-recipes')
    expect(screen.getByRole('link', { name: 'My favorites' })).toHaveAttribute('href', '/favorites')

    fireEvent.click(screen.getByRole('button', { name: 'Log out' }))

    expect(api.logout).toHaveBeenCalledOnce()
    expect(screen.getByRole('link', { name: 'Log in' })).toBeInTheDocument()
    expect(screen.queryByText('ana@example.com')).not.toBeInTheDocument()
    expect(screen.getByText('Home page')).toBeInTheDocument()
  })

  it('shows the login page when the API says the login expired', async () => {
    api.getToken.mockReturnValue('abc')
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    renderHeader()
    expect(await screen.findByText('ana@example.com')).toBeInTheDocument()

    // services/api.js calls this handler after deleting the token on a 401.
    const handler = api.setUnauthorizedHandler.mock.calls.at(-1)[0]
    act(() => handler())

    expect(screen.getByText('Login page')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Log in' })).toBeInTheDocument()
  })
})
