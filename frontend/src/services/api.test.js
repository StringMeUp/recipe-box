import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  ask,
  createRecipe,
  deleteRecipe,
  getMe,
  getRecipes,
  getToken,
  login,
  logout,
  register,
  setFavorite,
  setUnauthorizedHandler,
  updateRecipe,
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

  it('shows a 429 with the API message and keeps the login', async () => {
    localStorage.setItem('token', 'abc')
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    const message = "You've asked a lot of questions. Please try again later."
    fetchMock.mockResolvedValueOnce(reply(429, { detail: message }))

    await expect(ask('soup?')).rejects.toMatchObject({ status: 429, message })
    expect(getToken()).toBe('abc')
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

  it('sends mine and favorites only when they are true', async () => {
    fetchMock.mockResolvedValue(reply(200, { items: [], total: 0 }))

    await getRecipes({ mine: true, favorites: false, limit: 12 })
    await getRecipes({ favorites: true })

    const params = (call) => Object.fromEntries(new URL(fetchMock.mock.calls[call][0]).searchParams)
    expect(params(0)).toEqual({ mine: 'true', limit: '12' })
    expect(params(1)).toEqual({ favorites: 'true' })
  })

  it('gives the field errors of a 422 by field name', async () => {
    fetchMock.mockResolvedValueOnce(
      reply(422, {
        detail: [
          { loc: ['body', 'title'], msg: 'String should have at least 1 character' },
          { loc: ['body', 'title'], msg: 'A second message' },
          { loc: ['body', 'servings'], msg: 'Input should be less than or equal to 50' },
        ],
      }),
    )

    const error = await createRecipe({}).catch((err) => err)

    expect(error.status).toBe(422)
    expect(error.fields).toEqual({
      title: 'String should have at least 1 character',
      servings: 'Input should be less than or equal to 50',
    })
  })

  it('creates, updates, deletes and favorites with the right method and body', async () => {
    localStorage.setItem('token', 'abc')
    fetchMock
      .mockResolvedValueOnce(reply(201, { id: 5 }))
      .mockResolvedValueOnce(reply(200, { id: 5 }))
      .mockResolvedValueOnce({
        ok: true,
        status: 204,
        json: async () => {
          throw new Error()
        },
      })
      .mockResolvedValueOnce(reply(200, { id: 5, is_favorite: true }))

    expect(await createRecipe({ title: 'Soup' })).toEqual({ id: 5 })
    await updateRecipe(5, { title: 'Soup 2' })
    expect(await deleteRecipe(5)).toBeNull()
    expect(await setFavorite(5, true)).toEqual({ id: 5, is_favorite: true })

    const calls = fetchMock.mock.calls.map(([url, options]) => [
      new URL(url).pathname,
      options.method,
      options.body && JSON.parse(options.body),
    ])
    expect(calls).toEqual([
      ['/api/recipes', 'POST', { title: 'Soup' }],
      ['/api/recipes/5', 'PUT', { title: 'Soup 2' }],
      ['/api/recipes/5', 'DELETE', undefined],
      ['/api/recipes/5/favorite', 'PUT', { is_favorite: true }],
    ])
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe('Bearer abc')
  })
})
