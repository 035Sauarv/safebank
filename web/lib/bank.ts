import { cookies } from 'next/headers'
import { notFound, redirect } from 'next/navigation'

const PAYMENT_URL = process.env.PAYMENT_URL ?? 'http://127.0.0.1:8300'

export async function bankGet<T> (path: string): Promise<T> {
  const token = (await cookies()).get('session')?.value
  if (!token) redirect('/')

  const response = await fetch(`${PAYMENT_URL}${path}`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: 'no-store'
  })
  if (response.status === 401) redirect('/')
  if (response.status === 404) notFound()
  if (!response.ok) throw new Error('The bank is not available')
  return response.json()
}
