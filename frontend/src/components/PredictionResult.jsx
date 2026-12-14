import { CircleAlert, Leaf, ShieldQuestion } from 'lucide-react'
import Alert from './ui/Alert'
import ConfidenceBar from './ConfidenceBar'

function CropDiseaseBadge({ isHealthy }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${
        isHealthy ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
      }`}
    >
      {isHealthy ? <Leaf className="h-3.5 w-3.5" /> : <CircleAlert className="h-3.5 w-3.5" />}
      {isHealthy ? 'Healthy' : 'Possible disease'}
    </span>
  )
}

export default function PredictionResult({ result }) {
  const { status, reason, top_predictions: predictions, blur_score: blurScore } = result
  const top = predictions[0]

  if (status === 'uncertain') {
    return (
      <div className="space-y-5">
        <Alert variant="warning" title="Result is uncertain">
          {reason || 'The model could not confidently identify this image.'}
        </Alert>
        <div>
          <p className="mb-2 text-sm font-medium text-slate-900">Closest guesses (low confidence)</p>
          <div className="space-y-3">
            {predictions.map((p) => (
              <ConfidenceBar key={p.label} label={`${p.crop} — ${p.disease}`} confidence={p.confidence} />
            ))}
          </div>
        </div>
        <p className="flex items-start gap-2 text-xs text-slate-500">
          <ShieldQuestion className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          Try a clearer, closer photo of a single leaf in good light, showing the affected area.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-5">
      <div className="rounded-xl bg-slate-50 p-4">
        <div className="flex items-center justify-between gap-3">
          <div>
            <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{top.crop}</p>
            <p className="text-lg font-semibold text-slate-900">{top.disease}</p>
          </div>
          <CropDiseaseBadge isHealthy={top.is_healthy} />
        </div>
      </div>

      {reason && (
        <Alert variant="warning" title="Image quality note">
          {reason}
        </Alert>
      )}

      <div>
        <p className="mb-2 text-sm font-medium text-slate-900">Top matches</p>
        <div className="space-y-3">
          {predictions.map((p, index) => (
            <ConfidenceBar
              key={p.label}
              label={`${p.crop} — ${p.disease}`}
              confidence={p.confidence}
              highlight={index === 0}
            />
          ))}
        </div>
      </div>

      <p className="text-xs text-slate-400">Image sharpness score: {blurScore}</p>

      <Alert variant="info" title="Care and prevention guidance is not connected yet">
        A grounded explanation with cited sources will be added once the knowledge base and retrieval
        pipeline are built.
      </Alert>
    </div>
  )
}