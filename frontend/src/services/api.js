const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const TOKEN_KEY = 'token'

// Called when a request that sent a token gets 401: the login is gone or expired.
// AuthProvider sets it, so this file doesn't need to know about React or routes.
let onUnauthorized = null

export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

// FastAPI sends {"detail": "..."} for our own errors, and a list for validation errors (422).
function errorMessage(status, detail) {
  if (typeof detail === 'string') return detail
  if (status === 422) return 'Please check the form and try again.'
  return `Something went wrong (${status}).`
}

async function request(path, { method = 'GET', body, auth = true } = {}) {
  const token = auth ? getToken() : null
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  let response
  try {
    response = await fetch(`${API_URL}/api${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, 'Could not reach the server.')
  }

  if (response.status === 401 && token) {
    localStorage.removeItem(TOKEN_KEY)
    onUnauthorized?.()
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new ApiError(response.status, errorMessage(response.status, data.detail))
  }
  return response.status === 204 ? null : response.json()
}

// Register and log in send no token: a wrong password must show an error, not log out.
export function register(email, password) {
  return request('/auth/register', { method: 'POST', body: { email, password }, auth: false })
}

export async function login(email, password) {
  const data = await request('/auth/login', {
    method: 'POST',
    body: { email, password },
    auth: false,
  })
  localStorage.setItem(TOKEN_KEY, data.access_token)
}

export function logout() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getMe() {
  return request('/auth/me')
}

export function getTags() {
  return request('/tags')
}

// Only filters with a value go into the query string, so "All" sends no tag at all.
export function getRecipes({ tag, q, limit, offset } = {}) {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries({ tag, q, limit, offset })) {
    if (value !== undefined && value !== null && value !== '') params.set(key, value)
  }
  const query = params.toString()
  return request(query ? `/recipes?${query}` : '/recipes')
}

export function getRecipe(id) {
  return request(`/recipes/${id}`)
}
