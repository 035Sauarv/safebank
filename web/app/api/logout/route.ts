import { cookies } from 'next/headers'
import { NextResponse } from 'next/server'

const AUTH_URL = process.env.AUTH_URL ?? 'http://127.0.0.1:8400'

export async function POST () {
  const token = (await cookies()).get('session')?.value
  if (token) {
    await fetch(`${AUTH_URL}/logout`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` }
    }).catch(() => null)
  }

  const reply = new NextResponse(null, {
    status: 303,
    headers: { Location: '/' }
  })
  reply.cookies.delete('session')
  return reply
}
