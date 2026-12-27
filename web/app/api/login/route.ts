import { NextResponse } from 'next/server'

const AUTH_URL = process.env.AUTH_URL ?? 'http://127.0.0.1:8400'

export async function POST (request: Request) {
  const { email, password } = await request.json()

  let response: Response
  try {
    response = await fetch(`${AUTH_URL}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    })
  } catch {
    return NextResponse.json(
      { detail: 'Login is not available' },
      { status: 503 }
    )
  }

  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const detail =
      typeof data.detail === 'string' ? data.detail : 'Login failed'
    return NextResponse.json({ detail }, { status: response.status })
  }

  const reply = NextResponse.json({ status: 'ok' })
  reply.cookies.set('session', data.token, {
    httpOnly: true,
    sameSite: 'strict',
    secure: process.env.NODE_ENV === 'production',
    maxAge: 15 * 60,
    path: '/'
  })
  return reply
}
