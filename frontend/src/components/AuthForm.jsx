import { useState } from 'react'

// The email and password form shared by the login and register pages.
// onSubmit(email, password) throws an error whose message is shown under the form.
function AuthForm({ title, submitLabel, passwordAutoComplete, onSubmit, children }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [sending, setSending] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError(null)
    setSending(true)
    try {
      await onSubmit(email, password)
    } catch (err) {
      setError(err.message)
    } finally {
      setSending(false)
    }
  }

  return (
    <main className="mx-auto my-12 max-w-md px-4">
      <form onSubmit={handleSubmit} className="card flex flex-col gap-5 p-8">
        <h1 className="text-3xl font-extrabold tracking-tight">{title}</h1>
        <label className="flex flex-col gap-1.5 text-sm font-semibold text-stone-700">
          Email
          <input
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="input font-normal"
          />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-semibold text-stone-700">
          Password
          <input
            type="password"
            required
            minLength={8}
            maxLength={128}
            autoComplete={passwordAutoComplete}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="input font-normal"
          />
        </label>
        {error && (
          <p role="alert" className="text-red-600">
            {error}
          </p>
        )}
        <button type="submit" disabled={sending} className="btn btn-primary">
          {submitLabel}
        </button>
      </form>
      <p className="mt-6 text-center text-sm text-stone-600">{children}</p>
    </main>
  )
}

export default AuthForm
