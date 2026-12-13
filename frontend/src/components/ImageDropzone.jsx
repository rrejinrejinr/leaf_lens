import { useRef, useState } from 'react'
import { ImageUp } from 'lucide-react'
import { ACCEPTED_TYPES, MAX_UPLOAD_MB } from '../config'

export default function ImageDropzone({ onFile, onReject, disabled = false }) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)

  function handleFiles(fileList) {
    const file = fileList && fileList[0]
    if (!file) return
    if (!ACCEPTED_TYPES.includes(file.type)) {
      onReject('Unsupported file type. Please upload a JPG, PNG, or WEBP image.')
      return
    }
    if (file.size > MAX_UPLOAD_MB * 1024 * 1024) {
      onReject(`The file is too large. Maximum size is ${MAX_UPLOAD_MB} MB.`)
      return
    }
    onFile(file)
  }

  function handleDrop(event) {
    event.preventDefault()
    setDragging(false)
    if (!disabled) handleFiles(event.dataTransfer.files)
  }

  function openPicker() {
    if (!disabled) inputRef.current?.click()
  }

  return (
    <div
      role="button"
      tabIndex={0}
      aria-label="Upload a leaf photo"
      onClick={openPicker}
      onKeyDown={(event) => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault()
          openPicker()
        }
      }}
      onDragOver={(event) => {
        event.preventDefault()
        if (!disabled) setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-12 text-center transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-600 ${
        dragging
          ? 'border-emerald-500 bg-emerald-50'
          : 'border-slate-300 bg-slate-50 hover:border-emerald-400 hover:bg-emerald-50/50'
      } ${disabled ? 'pointer-events-none opacity-60' : ''}`}
    >
      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-white shadow-sm ring-1 ring-slate-200">
        <ImageUp className="h-6 w-6 text-emerald-600" aria-hidden="true" />
      </div>
      <p className="mt-4 text-sm font-semibold text-slate-900">Drag and drop a leaf photo here</p>
      <p className="mt-1 text-sm text-slate-500">or click to browse</p>
      <p className="mt-3 text-xs text-slate-400">JPG, PNG or WEBP, up to {MAX_UPLOAD_MB} MB</p>
      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
        className="hidden"
        onClick={(event) => event.stopPropagation()}
        onChange={(event) => {
          handleFiles(event.target.files)
          event.target.value = ''
        }}
      />
    </div>
  )
}