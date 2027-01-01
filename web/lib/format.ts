export function rupees (paise: number) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR'
  }).format(paise / 100)
}

const HOLD_MINUTES = 30

export function sendsAt (heldSince: string) {
  const time = new Date(heldSince).getTime() + HOLD_MINUTES * 60_000
  return new Date(time).toLocaleTimeString('en-IN', {
    timeZone: 'Asia/Kolkata',
    hour: 'numeric',
    minute: '2-digit'
  })
}

export function dateTime (value: string) {
  return new Date(value).toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    day: 'numeric',
    month: 'short',
    hour: 'numeric',
    minute: '2-digit'
  })
}
