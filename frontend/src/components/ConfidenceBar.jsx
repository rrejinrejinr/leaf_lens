export default function ConfidenceBar({ label, confidence, highlight = false }) {
  const percent = Math.round(confidence * 100)
  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-sm">
        <span className={highlight ? 'font-semibold text-slate-900' : 'text-slate-600'}>{label}</span>
        <span className={highlight ? 'font-semibold text-slate-900' : 'text-slate-500'}>{percent}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
        <div
          className={`h-full rounded-full ${highlight ? 'bg-emerald-600' : 'bg-slate-300'}`}
          style={{ width: `${percent}%` }}
        />
      </div>
    </div>
  )
}