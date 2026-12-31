import { useState, type FormEvent } from 'react'
import { logIn, type User } from './api'

const field =
  'mt-1 w-full rounded-md border border-slate-400 bg-white px-3 py-2 focus:outline-2 focus:outline-teal-700'
const button =
  'w-full rounded-md bg-teal-800 px-3 py-2 font-semibold text-white hover:bg-teal-900 disabled:opacity-60'

export default function App() {
  const [user, setUser] = useState<User | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    setBusy(true)
    setError('')
    try {
      setUser(await logIn(String(data.get('email')), String(data.get('password'))))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Login failed.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="min-h-screen bg-slate-100 px-4 py-16 text-slate-900">
      <div className="mx-auto max-w-sm">
        <h1 className="text-4xl font-bold text-teal-900">Stara</h1>
        {user ? (
          <div className="mt-6 space-y-4">
            <p>
              Logged in as <strong>{user.email}</strong> ({user.role}).
            </p>
            <button className={button} onClick={() => setUser(null)}>
              Log out
            </button>
          </div>
        ) : (
          <form className="mt-6 space-y-4" onSubmit={submit}>
            <label className="block">
              Email
              <input className={field} name="email" type="email" required />
            </label>
            <label className="block">
              Password
              <input className={field} name="password" type="password" required maxLength={128} />
            </label>
            {error && (
              <p role="alert" className="text-red-700">
                {error}
              </p>
            )}
            <button className={button} disabled={busy}>
              {busy ? 'Logging in' : 'Log in'}
            </button>
          </form>
        )}
      </div>
    </main>
  )
}
