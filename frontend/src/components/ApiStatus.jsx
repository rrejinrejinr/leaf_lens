import { useEffect, useState } from 'react'
import { getHealth } from '../api/client'

const STATES = {
  checking: { dot: 'bg-slate-300', text: 'Checking API…' },
  online: { dot: 'bg-emerald-500', text: 'API online' },
  offline: { dot: 'bg-red-500', text: 'API offline. Start the backend.' },
}

export default function ApiStatus() {
  const [state, setState] = useState('checking')

  useEffect(() => {
    let cancelled = false

    async function check() {
      try {
        await getHealth()
        if (!cancelled) setState('online')
      } catch {
        if (!cancelled) setState('offline')
      }
    }

    check()
    const timer = setInterval(check, 30000)
    return () => {
      cancelled = true
      clearInterval(timer)
    }
  }, [])

  const { dot, text } = STATES[state]
  return (
    <div className="flex items-center gap-2 text-xs font-medium text-slate-600" role="status">
      <span className={`h-2.5 w-2.5 rounded-full ${dot}`} />
      {text}
    </div>
  )
}