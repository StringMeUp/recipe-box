import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { checkHealth } from '../services/api.js'
import Home from './Home.jsx'

vi.mock('../services/api.js')

describe('Home', () => {
  it('shows connected when the API answers', async () => {
    checkHealth.mockResolvedValue(true)

    render(<Home />)

    expect(await screen.findByText('API: connected')).toBeInTheDocument()
  })

  it('shows unreachable when the API does not answer', async () => {
    checkHealth.mockResolvedValue(false)

    render(<Home />)

    expect(await screen.findByText('API: unreachable')).toBeInTheDocument()
  })
})
