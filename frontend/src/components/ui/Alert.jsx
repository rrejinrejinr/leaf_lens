import { CircleAlert, CircleCheck, Info, TriangleAlert } from 'lucide-react'

const VARIANTS = {
  error: { icon: CircleAlert, box: 'bg-red-50 text-red-900 ring-red-200', iconColor: 'text-red-500' },
  warning: { icon: TriangleAlert, box: 'bg-amber-50 text-amber-900 ring-amber-200', iconColor: 'text-amber-500' },
  info: { icon: Info, box: 'bg-sky-50 text-sky-900 ring-sky-200', iconColor: 'text-sky-500' },
  success: { icon: CircleCheck, box: 'bg-emerald-50 text-emerald-900 ring-emerald-200', iconColor: 'text-emerald-600' },
}

export default function Alert({ variant = 'info', title, children }) {
  const { icon: Icon, box, iconColor } = VARIANTS[variant]
  return (
    <div
      role={variant === 'error' ? 'alert' : 'status'}
      className={`flex gap-3 rounded-xl p-4 text-sm ring-1 ring-inset ${box}`}
    >
      <Icon className={`mt-0.5 h-5 w-5 shrink-0 ${iconColor}`} aria-hidden="true" />
      <div>
        {title && <p className="font-semibold">{title}</p>}
        {children && <div className={title ? 'mt-1' : ''}>{children}</div>}
      </div>
    </div>
  )
}