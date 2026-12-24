import { fireEvent, screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import Login from '../pages/Login.jsx'
import * as api from '../services/api.js'
import { renderWithAuth } from '../testUtils.jsx'
import RequireAuth from './RequireAuth.jsx'

vi.mock('../services/api.js')

function renderAt(path) {
  renderWithAuth(
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/secret"
        element={
          <RequireAuth>
            <p>Secret page</p>
          </RequireAuth>
        }
      />
    </Routes>,
    { initialEntry: path },
  )
}

describe('RequireAuth', () => {
  beforeEach(() => {
    vi.resetAllMocks()
  })

  it('sends a visitor to log in, then back to the page', async () => {
    api.getToken.mockReturnValue(null)
    api.login.mockResolvedValue()
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    renderAt('/secret')

    expect(screen.getByRole('heading', { name: 'Log in' })).toBeInTheDocument()
    expect(screen.queryByText('Secret page')).not.toBeInTheDocument()

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'ana@example.com' } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret123' } })
    fireEvent.click(screen.getByRole('button', { name: 'Log in' }))

    expect(await screen.findByText('Secret page')).toBeInTheDocument()
  })

  it('shows the page to a logged-in user once the login is checked', async () => {
    api.getToken.mockReturnValue('abc')
    api.getMe.mockResolvedValue({ id: 1, email: 'ana@example.com' })
    renderAt('/secret')

    expect(await screen.findByText('Secret page')).toBeInTheDocument()
  })
})
