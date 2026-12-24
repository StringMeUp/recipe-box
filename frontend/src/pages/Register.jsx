import { Link, useNavigate } from 'react-router-dom'
import AuthForm from '../components/AuthForm.jsx'
import { useAuth } from '../components/useAuth.js'

function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()

  async function handleSubmit(email, password) {
    await register(email, password)
    navigate('/', { replace: true })
  }

  return (
    <AuthForm
      title="Register"
      submitLabel="Create account"
      passwordAutoComplete="new-password"
      onSubmit={handleSubmit}
    >
      Already have an account?{' '}
      <Link to="/login" className="text-blue-600 hover:underline">
        Log in
      </Link>
    </AuthForm>
  )
}

export default Register
