import { API_PREFIX, API_URL } from '../config'

export class ApiError extends Error {
  constructor(message, { status, code } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

async function request(path, options = {}) {
  let response
  try {
    response = await fetch(`${API_URL}${path}`, options)
  } catch {
    throw new ApiError('Cannot reach the server. Is the backend running?', {
      code: 'network_error',
    })
  }

  let body = null
  try {
    body = await response.json()
  } catch {
    // The response had no JSON body.
  }

  if (!response.ok) {
    const message =
      body?.error?.message ||
      (response.status === 422
        ? 'The server could not read the upload. Please try another file.'
        : `Request failed (status ${response.status}).`)
    throw new ApiError(message, { status: response.status, code: body?.error?.code })
  }
  return body
}

export const getHealth = () => request('/health')

export function predictDisease(file) {
  const form = new FormData()
  form.append('file', file) // the field name must match the backend parameter: "file"
  return request(`${API_PREFIX}/predict`, { method: 'POST', body: form })
}

export function askAssistant(question, { crop = null, topK = 5 } = {}) {
  return request(`${API_PREFIX}/chat/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, crop, top_k: topK }),
  })
}

export function listDocuments() {
  return request(`${API_PREFIX}/knowledge/documents`)
}

export function uploadDocument({ file, title, publisher, sourceUrl, crop }) {
  const form = new FormData()
  form.append('file', file)
  form.append('title', title)
  if (publisher) form.append('publisher', publisher)
  if (sourceUrl) form.append('source_url', sourceUrl)
  if (crop) form.append('crop', crop)
  return request(`${API_PREFIX}/knowledge/documents`, { method: 'POST', body: form })
}

export function deleteDocument(id) {
  return request(`${API_PREFIX}/knowledge/documents/${id}`, { method: 'DELETE' })
}