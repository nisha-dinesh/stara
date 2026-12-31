import { useEffect, useState, type FormEvent } from 'react'
import { createIncident, listIncidents, resolveIncident, type Incident, type Session } from './api'
import { button, field } from './styles'

export default function Incidents({ session }: { session: Session }) {
  const { token, user } = session
  const canWrite = user.role === 'admin' || user.role === 'engineer'
  const [items, setItems] = useState<Incident[] | null>(null)
  const [error, setError] = useState('')

  const fail = (problem: unknown) =>
    setError(problem instanceof Error ? problem.message : 'Something went wrong.')

  useEffect(() => {
    listIncidents(token).then(setItems).catch(fail)
  }, [token])

  async function run(action: () => Promise<unknown>) {
    setError('')
    try {
      await action()
      setItems(await listIncidents(token))
      return true
    } catch (problem) {
      fail(problem)
      return false
    }
  }

  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const data = Object.fromEntries(new FormData(form))
    const saved = await run(() =>
      createIncident(token, { ...data, started_at: new Date().toISOString() }),
    )
    if (saved) form.reset()
  }

  return (
    <section className="mt-6 space-y-6">
      {canWrite && (
        <form className="space-y-3 rounded-lg bg-white p-4" onSubmit={add}>
          <h2 className="text-xl font-semibold">Report an incident</h2>
          <label className="block">
            What broke?
            <input className={field} name="title" required minLength={3} maxLength={200} />
          </label>
          <label className="block">
            Service
            <input className={field} name="service" required maxLength={100} />
          </label>
          <label className="block">
            Severity (sev1 is the worst)
            <select className={field} name="severity" defaultValue="sev3">
              <option>sev1</option>
              <option>sev2</option>
              <option>sev3</option>
              <option>sev4</option>
            </select>
          </label>
          <button className={button}>Report incident</button>
        </form>
      )}

      {error && <p role="alert" className="text-red-700">{error}</p>}

      <div>
        <h2 className="text-xl font-semibold">Incidents</h2>
        {items === null && !error && <p>Loading</p>}
        {items?.length === 0 && <p>No incidents yet.</p>}
        <ul className="mt-2 space-y-2">
          {items?.map((item) => (
            <li key={item.id} className="flex items-center justify-between gap-3 rounded-lg bg-white p-4">
              <div className="min-w-0 break-words">
                <p className="font-semibold">{item.title}</p>
                <p className="text-sm text-slate-600">
                  {item.severity} | {item.service} | {item.status} |{' '}
                  {new Date(item.started_at).toLocaleString()}
                </p>
              </div>
              {canWrite && item.status !== 'resolved' && (
                <button className={button} onClick={() => run(() => resolveIncident(token, item.id))}>
                  Resolve
                </button>
              )}
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
