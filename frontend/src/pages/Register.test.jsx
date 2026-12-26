import { fireEvent, screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as api from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import Register from './Register.jsx'

vi.mock('../services/api.js')

function fillAndSubmit(email, password) {
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: password } })
  fireEvent.click(screen.getByRole('button', { name: 'Create account' }))
}

describe('Register', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    api.getToken.mockReturnValue(null)
    renderWithAuth(
      <Routes>
        <Route path="/" element={<p>Home page</p>} />
        <Route path="/register" element={<Register />} />
      </Routes>,
      { initialEntry: '/register' },
    )
  })

  it('registers, logs the new user in and goes home', async () => {
    api.register.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    api.login.mockResolvedValue()
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })

    fillAndSubmit('ana@example.com', 'secret123')

    expect(await screen.findByText('Home page')).toBeInTheDocument()
    expect(api.register).toHaveBeenCalledWith('ana@example.com', 'secret123')
    expect(api.login).toHaveBeenCalledWith('ana@example.com', 'secret123')
  })

  it('shows the error for an email that is taken', async () => {
    api.register.mockRejectedValue(new Error('Email already registered'))

    fillAndSubmit('ana@example.com', 'secret123')

    expect(await screen.findByRole('alert')).toHaveTextContent('Email already registered')
    expect(api.login).not.toHaveBeenCalled()
  })

  it('shows the rate limit message after too many tries', async () => {
    api.register.mockRejectedValue(new Error('Too many tries. Please wait a minute and try again.'))

    fillAndSubmit('ana@example.com', 'secret123')

    expect(await screen.findByRole('alert')).toHaveTextContent('Too many tries. Please wait a minute and try again.')
    expect(api.login).not.toHaveBeenCalled()
  })
})
