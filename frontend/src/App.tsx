import { useState, type FormEvent } from 'react'
import { logIn, type Session } from './api'
import Incidents from './Incidents'
import { button, field } from './styles'

export default function App() {
  const [session, setSession] = useState<Session | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    setBusy(true)
    setError('')
    try {
      setSession(await logIn(String(data.get('email')), String(data.get('password'))))
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Login failed.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="min-h-screen bg-slate-100 px-4 py-10 text-slate-900">
      <div className="mx-auto max-w-2xl">
        <h1 className="text-4xl font-bold text-teal-900">Stara</h1>
        {session ? (
          <>
            <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
              <p>{session.user.email} ({session.user.role})</p>
              <button className={button} onClick={() => setSession(null)}>Log out</button>
            </div>
            <Incidents session={session} />
          </>
        ) : (
          <form className="mt-6 max-w-sm space-y-4" onSubmit={submit}>
            <label className="block">
              Email
              <input className={field} name="email" type="email" required />
            </label>
            <label className="block">
              Password
              <input className={field} name="password" type="password" required maxLength={128} />
            </label>
            {error && <p role="alert" className="text-red-700">{error}</p>}
            <button className={`${button} w-full`} disabled={busy}>
              {busy ? 'Logging in' : 'Log in'}
            </button>
          </form>
        )}
      </div>
    </main>
  )
}
