import { render } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import AuthProvider from './components/AuthProvider.jsx'

// Renders ui inside a router and the real AuthProvider, starting at the given entry.
// Tests mock services/api.js, so no request leaves the test.
export function renderWithAuth(ui, { initialEntry = '/' } = {}) {
  return render(
    <MemoryRouter initialEntries={[initialEntry]}>
      <AuthProvider>{ui}</AuthProvider>
    </MemoryRouter>,
  )
}
