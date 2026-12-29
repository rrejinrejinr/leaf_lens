import { useEffect, useState } from 'react'
import { BookOpenText, Trash2, UploadCloud } from 'lucide-react'
import { deleteDocument, listDocuments, uploadDocument } from '../api/client'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import EmptyState from '../components/ui/EmptyState'
import PageHeader from '../components/ui/PageHeader'
import Spinner from '../components/ui/Spinner'
import { formatBytes } from '../utils/format'

const CROPS = ['', 'tomato', 'potato', 'apple']

const STATUS_STYLES = {
  processing: 'bg-amber-50 text-amber-700 ring-amber-200',
  ready: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  failed: 'bg-red-50 text-red-700 ring-red-200',
}

function StatusBadge({ status }) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset ${
        STATUS_STYLES[status] || 'bg-slate-50 text-slate-600 ring-slate-200'
      }`}
    >
      {status}
    </span>
  )
}

function UploadForm({ onUploaded }) {
  const [file, setFile] = useState(null)
  const [title, setTitle] = useState('')
  const [publisher, setPublisher] = useState('')
  const [sourceUrl, setSourceUrl] = useState('')
  const [crop, setCrop] = useState('')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')

  function reset() {
    setFile(null)
    setTitle('')
    setPublisher('')
    setSourceUrl('')
    setCrop('')
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!file || !title.trim()) return

    setStatus('loading')
    setError('')
    try {
      const doc = await uploadDocument({ file, title: title.trim(), publisher, sourceUrl, crop })
      onUploaded(doc)
      reset()
      setStatus('idle')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="mb-1.5 block text-sm font-medium text-slate-700" htmlFor="pdf-file">
          PDF file
        </label>
        <input
          id="pdf-file"
          type="file"
          accept="application/pdf"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="block w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-emerald-50 file:px-4 file:py-2 file:text-sm file:font-semibold file:text-emerald-700 hover:file:bg-emerald-100"
        />
        {file && (
          <p className="mt-1 text-xs text-slate-500">
            {file.name} ({formatBytes(file.size)})
          </p>
        )}
      </div>

      <div>
        <label className="mb-1.5 block text-sm font-medium text-slate-700" htmlFor="title">
          Title
        </label>
        <input
          id="title"
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="e.g. Tomato Late Blight Fact Sheet"
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500"
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label className="mb-1.5 block text-sm font-medium text-slate-700" htmlFor="publisher">
            Publisher <span className="font-normal text-slate-400">(optional)</span>
          </label>
          <input
            id="publisher"
            type="text"
            value={publisher}
            onChange={(e) => setPublisher(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500"
          />
        </div>
        <div>
          <label className="mb-1.5 block text-sm font-medium text-slate-700" htmlFor="crop">
            Crop <span className="font-normal text-slate-400">(optional)</span>
          </label>
          <select
            id="crop"
            value={crop}
            onChange={(e) => setCrop(e.target.value)}
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500"
          >
            {CROPS.map((c) => (
              <option key={c} value={c}>
                {c || 'Any'}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div>
        <label className="mb-1.5 block text-sm font-medium text-slate-700" htmlFor="source-url">
          Source URL <span className="font-normal text-slate-400">(optional)</span>
        </label>
        <input
          id="source-url"
          type="text"
          value={sourceUrl}
          onChange={(e) => setSourceUrl(e.target.value)}
          placeholder="https://…"
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500"
        />
      </div>

      {status === 'error' && (
        <Alert variant="error" title="Upload failed">
          {error}
        </Alert>
      )}

      <Button type="submit" loading={status === 'loading'} disabled={!file || !title.trim()} className="w-full">
        <UploadCloud className="h-4 w-4" aria-hidden="true" />
        {status === 'loading' ? 'Processing…' : 'Upload document'}
      </Button>
    </form>
  )
}

function DocumentRow({ document, onDeleted }) {
  const [deleting, setDeleting] = useState(false)

  async function handleDelete() {
    if (!confirm(`Delete "${document.title}"? This removes it from the knowledge base.`)) return
    setDeleting(true)
    try {
      await deleteDocument(document.id)
      onDeleted(document.id)
    } catch {
      setDeleting(false)
    }
  }

  return (
    <div className="flex items-center justify-between gap-4 rounded-xl border border-slate-200 p-4">
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <p className="truncate font-medium text-slate-900">{document.title}</p>
          <StatusBadge status={document.status} />
        </div>
        <p className="mt-0.5 truncate text-xs text-slate-500">
          {document.filename} · {document.page_count} page{document.page_count === 1 ? '' : 's'}
          {document.publisher ? ` · ${document.publisher}` : ''}
        </p>
        {document.status === 'failed' && document.error_message && (
          <p className="mt-1 text-xs text-red-600">{document.error_message}</p>
        )}
      </div>
      <button
        type="button"
        onClick={handleDelete}
        disabled={deleting}
        className="shrink-0 rounded-lg p-2 text-slate-400 hover:bg-red-50 hover:text-red-600 disabled:opacity-50"
        aria-label={`Delete ${document.title}`}
      >
        {deleting ? <Spinner className="h-4 w-4" /> : <Trash2 className="h-4 w-4" />}
      </button>
    </div>
  )
}

export default function KnowledgeBase() {
  const [documents, setDocuments] = useState([]);
  const [totalChunks, setTotalChunks] = useState(0);
  const [status, setStatus] = useState('loading');
  const [error, setError] = useState('');

  async function refresh() {
    setStatus('loading')
    try {
      const data = await listDocuments()
      setDocuments(data.documents)
      setTotalChunks(data.total_chunks)
      setStatus('idle')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  function handleUploaded(doc) {
    setDocuments((prev) => [doc, ...prev])
  }

 async function handleDeleted(id) {
  await refresh()
}

  return (
    <>
      <PageHeader
        title="Knowledge base"
        description="Upload PDFs so the Assistant can answer questions using their content."
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="Upload a document" description="PDFs with real, selectable text work best.">
          <UploadForm onUploaded={handleUploaded} />
        </Card>

        <Card
          title="Documents"
          description={status === 'idle' ? `${documents.length} document(s) · ${totalChunks} chunks indexed` : undefined}
        >
          {status === 'loading' && (
            <div className="flex justify-center py-10">
              <Spinner className="h-6 w-6 text-emerald-600" />
            </div>
          )}

          {status === 'error' && (
            <Alert variant="error" title="Could not load documents">
              {error}
            </Alert>
          )}

          {status === 'idle' && documents.length === 0 && (
            <EmptyState
              icon={BookOpenText}
              title="No documents yet"
              description="Upload a PDF to start building your knowledge base."
            />
          )}

          {status === 'idle' && documents.length > 0 && (
            <div className="space-y-3">
              {documents.map((document) => (
                <DocumentRow key={document.id} document={document} onDeleted={handleDeleted} />
              ))}
            </div>
          )}
        </Card>
      </div>
    </>
  )
}