import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import * as api from '../services/api.js'
import { AuthContext } from './useAuth.js'

function AuthProvider({ children }) {
  const navigate = useNavigate()
  const [user, setUser] = useState(null)
  // With a saved token we don't know the user until /me answers.
  const [loading, setLoading] = useState(() => Boolean(api.getToken()))

  useEffect(() => {
    api.setUnauthorizedHandler(() => {
      setUser(null)
      navigate('/login')
    })
    return () => api.setUnauthorizedHandler(null)
  }, [navigate])

  useEffect(() => {
    if (!api.getToken()) return
    api
      .getMe()
      .then(setUser)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  async function login(email, password) {
    await api.login(email, password)
    setUser(await api.getMe())
  }

  async function register(email, password) {
    await api.register(email, password)
    await login(email, password)
  }

  function logout() {
    api.logout()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export default AuthProvider
