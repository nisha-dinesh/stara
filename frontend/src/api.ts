export type User = { email: string; role: string }

async function read(response: Response) {
  if (response.status === 401) throw new Error('Wrong email or password.')
  if (response.status === 429) throw new Error('Too many tries. Wait 15 minutes.')
  if (!response.ok) throw new Error('Cannot reach Stara. Is the backend running?')
  return response.json()
}

export async function logIn(email: string, password: string): Promise<User> {
  const login = await fetch('/api/v1/auth/login', {
    method: 'POST',
    body: new URLSearchParams({ username: email, password }),
  })
  const { access_token } = await read(login)
  const me = await fetch('/api/v1/auth/me', {
    headers: { Authorization: `Bearer ${access_token}` },
  })
  return read(me)
}
