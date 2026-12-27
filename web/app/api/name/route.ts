import { cookies } from 'next/headers'
import { NextRequest, NextResponse } from 'next/server'

const PAYMENT_URL = process.env.PAYMENT_URL ?? 'http://127.0.0.1:8300'

export async function GET (request: NextRequest) {
  const token = (await cookies()).get('session')?.value
  if (!token)
    return NextResponse.json({ detail: 'Please log in' }, { status: 401 })

  const account = request.nextUrl.searchParams.get('account') ?? ''
  if (!/^\d{1,18}$/.test(account)) {
    return NextResponse.json(
      { detail: 'Enter an account number' },
      { status: 400 }
    )
  }

  try {
    const response = await fetch(`${PAYMENT_URL}/accounts/${account}/name`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: 'no-store'
    })
    return NextResponse.json(await response.json(), { status: response.status })
  } catch {
    return NextResponse.json(
      { detail: 'The bank is not available' },
      { status: 503 }
    )
  }
}
