import { useEffect, useState } from 'react'
import { Leaf, RotateCcw } from 'lucide-react'
import { predictDisease } from '../api/client'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import EmptyState from '../components/ui/EmptyState'
import PageHeader from '../components/ui/PageHeader'
import ImageDropzone from '../components/ImageDropzone'
import PredictionResult from '../components/PredictionResult'
import { formatBytes } from '../utils/format'

function ResultSkeleton() {
  return (
    <div className="animate-pulse space-y-4" aria-busy="true" aria-label="Analyzing image">
      <div className="h-20 rounded-xl bg-slate-100" />
      <div className="h-6 rounded-lg bg-slate-100" />
      <div className="h-6 rounded-lg bg-slate-100" />
      <div className="h-6 rounded-lg bg-slate-100" />
    </div>
  )
}

export default function Diagnose() {
  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [status, setStatus] = useState('idle')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null)
      return undefined
    }
    const url = URL.createObjectURL(file)
    setPreviewUrl(url)
    return () => URL.revokeObjectURL(url)
  }, [file])

  function handleFile(newFile) {
    setFile(newFile)
    setResult(null)
    setError('')
    setStatus('idle')
  }

  function handleReject(message) {
    setFile(null)
    setResult(null)
    setError(message)
    setStatus('error')
  }

  function handleReset() {
    setFile(null)
    setResult(null)
    setError('')
    setStatus('idle')
  }

  async function handleAnalyze() {
    if (!file) return
    setStatus('loading')
    setError('')
    try {
      const data = await predictDisease(file)
      setResult(data)
      setStatus('success')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  return (
    <>
      <PageHeader
        title="Diagnose a leaf"
        description="Upload a clear photo of a single leaf. The model predicts the most likely crop and disease."
      />

      <div className="mb-6">
        <Alert variant="warning" title="Experimental tool">
          Predictions are not a substitute for advice from an agricultural expert.
        </Alert>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="1. Upload a photo" description="Drag a file in or browse your device.">
          {!file ? (
            <ImageDropzone onFile={handleFile} onReject={handleReject} />
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-center rounded-xl bg-slate-100 p-2">
                {previewUrl && (
                  <img
                    src={previewUrl}
                    alt="Selected leaf"
                    className="max-h-80 w-full rounded-lg object-contain"
                  />
                )}
              </div>
              <p className="truncate text-sm text-slate-600">
                <span className="font-medium text-slate-900">{file.name}</span> ({formatBytes(file.size)})
              </p>
              <div className="flex flex-col gap-3 sm:flex-row">
                <Button onClick={handleAnalyze} loading={status === 'loading'} className="sm:flex-1">
                  {status === 'loading' ? 'Analyzing…' : 'Analyze image'}
                </Button>
                <Button variant="secondary" onClick={handleReset} disabled={status === 'loading'}>
                  <RotateCcw className="h-4 w-4" aria-hidden="true" />
                  Choose another
                </Button>
              </div>
            </div>
          )}

          <div className="mt-6 rounded-xl bg-slate-50 p-4 text-sm text-slate-600">
            <p className="font-medium text-slate-900">Tips for a good photo</p>
            <ul className="mt-2 list-disc space-y-1 pl-5">
              <li>One leaf, filling most of the frame</li>
              <li>Good daylight, in focus</li>
              <li>Show the affected area clearly</li>
            </ul>
          </div>
        </Card>

        <Card title="2. Result" description="The model's prediction for your image.">
          {status === 'idle' && (
            <EmptyState
              icon={Leaf}
              title="No analysis yet"
              description="Upload a leaf photo and select “Analyze image” to see results here."
            />
          )}

          {status === 'loading' && <ResultSkeleton />}

          {status === 'error' && (
            <Alert variant="error" title="Could not process the image">
              {error}
            </Alert>
          )}

          {status === 'success' && result && <PredictionResult result={result} />}
        </Card>
      </div>
    </>
  )
}