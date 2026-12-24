import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  getMe,
  getRecipes,
  getToken,
  login,
  logout,
  register,
  setUnauthorizedHandler,
} from './api.js'

function reply(status, body) {
  return { ok: status >= 200 && status < 300, status, json: async () => body }
}

describe('api', () => {
  let fetchMock

  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    localStorage.clear()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    setUnauthorizedHandler(null)
  })

  it('saves the token on login and sends it with later requests', async () => {
    fetchMock.mockResolvedValueOnce(reply(200, { access_token: 'abc', token_type: 'bearer' }))
    await login('ana@example.com', 'secret123')

    expect(getToken()).toBe('abc')
    const [url, options] = fetchMock.mock.calls[0]
    expect(url).toMatch(/\/api\/auth\/login$/)
    expect(JSON.parse(options.body)).toEqual({ email: 'ana@example.com', password: 'secret123' })

    fetchMock.mockResolvedValueOnce(reply(200, { id: 1, email: 'ana@example.com' }))
    expect(await getMe()).toEqual({ id: 1, email: 'ana@example.com' })
    expect(fetchMock.mock.calls[1][1].headers.Authorization).toBe('Bearer abc')
  })

  it('deletes the token on logout', () => {
    localStorage.setItem('token', 'abc')

    logout()

    expect(getToken()).toBeNull()
  })

  it('deletes the token and calls the handler on a 401 with a token', async () => {
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    localStorage.setItem('token', 'expired')
    fetchMock.mockResolvedValueOnce(
      reply(401, { detail: 'Not logged in, or the login has expired' }),
    )

    await expect(getMe()).rejects.toThrow('Not logged in, or the login has expired')

    expect(getToken()).toBeNull()
    expect(handler).toHaveBeenCalledOnce()
  })

  it('shows a wrong password as an error without calling the handler', async () => {
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    localStorage.setItem('token', 'old')
    fetchMock.mockResolvedValueOnce(reply(401, { detail: 'Incorrect email or password' }))

    await expect(login('ana@example.com', 'wrongpass')).rejects.toThrow(
      'Incorrect email or password',
    )

    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBeUndefined()
    expect(handler).not.toHaveBeenCalled()
  })

  it('turns a validation error list into a readable message', async () => {
    fetchMock.mockResolvedValueOnce(reply(422, { detail: [{ loc: ['body', 'email'] }] }))

    await expect(register('not-an-email', 'secret123')).rejects.toThrow(
      'Please check the form and try again.',
    )
  })

  it('reports an unreachable server', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))

    await expect(getMe()).rejects.toThrow('Could not reach the server.')
  })

  it('leaves empty filters out of the recipe query string', async () => {
    fetchMock.mockResolvedValue(reply(200, { items: [], total: 0 }))

    await getRecipes({ tag: 'Dessert', q: '', limit: 12, offset: 0 })
    await getRecipes()

    const [first] = fetchMock.mock.calls[0]
    expect(new URL(first).pathname).toBe('/api/recipes')
    expect(Object.fromEntries(new URL(first).searchParams)).toEqual({
      tag: 'Dessert',
      limit: '12',
      offset: '0',
    })
    expect(fetchMock.mock.calls[1][0]).toMatch(/\/api\/recipes$/)
  })
})
