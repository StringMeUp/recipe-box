import { useEffect, useState } from 'react'
import { checkHealth } from '../services/api.js'

function Home() {
  const [status, setStatus] = useState('checking')

  useEffect(() => {
    checkHealth().then((ok) => setStatus(ok ? 'connected' : 'unreachable'))
  }, [])

  return (
    <main className="flex flex-col items-center gap-2 py-16">
      <h1 className="text-2xl font-semibold">Recipe Box</h1>
      {status === 'checking' && <p className="text-gray-500">Checking API…</p>}
      {status === 'connected' && <p className="text-green-600">API: connected</p>}
      {status === 'unreachable' && <p className="text-red-600">API: unreachable</p>}
    </main>
  )
}

export default Home
