import { fireEvent, screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as api from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import Login from './Login.jsx'

vi.mock('../services/api.js')

function fillAndSubmit(email, password) {
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: password } })
  fireEvent.click(screen.getByRole('button', { name: 'Log in' }))
}

function renderLogin(initialEntry) {
  renderWithAuth(
    <Routes>
      <Route path="/" element={<p>Home page</p>} />
      <Route path="/login" element={<Login />} />
      <Route path="/my-recipes" element={<p>My recipes page</p>} />
    </Routes>,
    { initialEntry },
  )
}

describe('Login', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    api.getToken.mockReturnValue(null)
  })

  it('logs in and returns to the page that asked for a login', async () => {
    api.login.mockResolvedValue()
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    renderLogin({ pathname: '/login', state: { from: '/my-recipes' } })

    fillAndSubmit('ana@example.com', 'secret123')

    expect(await screen.findByText('My recipes page')).toBeInTheDocument()
    expect(api.login).toHaveBeenCalledWith('ana@example.com', 'secret123')
  })

  it('goes home after logging in when no page asked for it', async () => {
    api.login.mockResolvedValue()
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    renderLogin('/login')

    fillAndSubmit('ana@example.com', 'secret123')

    expect(await screen.findByText('Home page')).toBeInTheDocument()
  })

  it('shows the error for a wrong email or password', async () => {
    api.login.mockRejectedValue(new Error('Incorrect email or password'))
    renderLogin('/login')

    fillAndSubmit('ana@example.com', 'wrongpass')

    expect(await screen.findByRole('alert')).toHaveTextContent('Incorrect email or password')
    expect(screen.getByRole('button', { name: 'Log in' })).toBeEnabled()
  })

  it('shows the rate limit message after too many tries', async () => {
    api.login.mockRejectedValue(new Error('Too many tries. Please wait a minute and try again.'))
    renderLogin('/login')

    fillAndSubmit('ana@example.com', 'wrongpass')

    expect(await screen.findByRole('alert')).toHaveTextContent('Too many tries. Please wait a minute and try again.')
  })
})
