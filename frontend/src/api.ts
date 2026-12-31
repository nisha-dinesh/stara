export type User = { email: string; role: string }
export type Session = { token: string; user: User }
export type Incident = {
  id: string
  title: string
  service: string
  severity: string
  status: string
  started_at: string
}

async function request(path: string, token: string, method = 'GET', body?: object) {
  const response = await fetch(`/api/v1${path}`, {
    method,
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: body && JSON.stringify(body),
  })
  if (response.status === 401) throw new Error('Session ended. Please log out and log in.')
  if (response.status === 403) throw new Error('You do not have permission.')
  if (response.status === 422) throw new Error('Please check what you typed.')
  if (!response.ok) throw new Error('Something went wrong.')
  return response.json()
}

export async function logIn(email: string, password: string): Promise<Session> {
  const response = await fetch('/api/v1/auth/login', {
    method: 'POST',
    body: new URLSearchParams({ username: email, password }),
  })
  if (response.status === 401) throw new Error('Wrong email or password.')
  if (response.status === 429) throw new Error('Too many tries. Wait 15 minutes.')
  if (!response.ok) throw new Error('Cannot reach Stara. Is the backend running?')
  const token: string = (await response.json()).access_token
  return { token, user: await request('/auth/me', token) }
}

export const listIncidents = (token: string): Promise<Incident[]> =>
  request('/incidents', token)
export const createIncident = (token: string, data: object) =>
  request('/incidents', token, 'POST', data)
export const resolveIncident = (token: string, id: string) =>
  request(`/incidents/${id}`, token, 'PATCH', { status: 'resolved' })
