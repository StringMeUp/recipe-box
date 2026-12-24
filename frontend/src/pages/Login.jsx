import { Link, useLocation, useNavigate } from 'react-router-dom'
import AuthForm from '../components/AuthForm.jsx'
import { useAuth } from '../components/useAuth.js'

function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  // Set by RequireAuth when a protected page sent the visitor here.
  const from = location.state?.from ?? '/'

  async function handleSubmit(email, password) {
    await login(email, password)
    navigate(from, { replace: true })
  }

  return (
    <AuthForm
      title="Log in"
      submitLabel="Log in"
      passwordAutoComplete="current-password"
      onSubmit={handleSubmit}
    >
      No account yet?{' '}
      <Link to="/register" className="text-blue-600 hover:underline">
        Register
      </Link>
    </AuthForm>
  )
}

export default Login
