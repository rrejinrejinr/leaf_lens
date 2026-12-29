import { useRef, useState } from 'react'
import { BookOpen, MessageSquareText, Send } from 'lucide-react'
import { askAssistant } from '../api/client'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import EmptyState from '../components/ui/EmptyState'
import PageHeader from '../components/ui/PageHeader'
import Spinner from '../components/ui/Spinner'
import Markdown from '../components/ui/Markdown'



function Message({ message }) {
  const isUser = message.role === 'user'
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm ${
          isUser ? 'bg-emerald-600 text-white' : 'bg-slate-100 text-slate-900'
        }`}
      >
        <Markdown text={message.content} />
      </div>
    </div>
  )
}

export default function Assistant() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')
  const bottomRef = useRef(null)

  function scrollToBottom() {
    requestAnimationFrame(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    const question = input.trim()
    if (!question || status === 'loading') return

    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setInput('')
    setError('')
    setStatus('loading')
    scrollToBottom()

    try {
      const data = await askAssistant(question)
      setMessages((prev) => [...prev, { role: 'assistant', content: data.answer, sources: data.sources }])
      setStatus('idle')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
    scrollToBottom()
  }

  return (
    <>
      <PageHeader
        title="Assistant"
        description="Ask questions about crop diseases. Answers are grounded in the documents in your knowledge base."
      />

      <Card className="flex h-[65vh] flex-col p-0 sm:p-0">
        <div className="flex-1 space-y-4 overflow-y-auto p-5">
          {messages.length === 0 && (
            <EmptyState
              icon={MessageSquareText}
              title="No messages yet"
              description='Ask something like "What causes tomato late blight?"'
            />
          )}

          {messages.map((message, i) => (
            <Message key={i} message={message} />
          ))}

          {status === 'loading' && (
            <div className="flex justify-start">
              <div className="flex items-center gap-2 rounded-2xl bg-slate-100 px-4 py-3 text-sm text-slate-500">
                <Spinner className="h-4 w-4" />
                Thinking…
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {status === 'error' && (
          <div className="px-5">
            <Alert variant="error" title="Could not get an answer">
              {error}
            </Alert>
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex items-center gap-3 border-t border-slate-200 p-4">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about a crop disease…"
            disabled={status === 'loading'}
            className="flex-1 rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500 disabled:opacity-50"
          />
          <Button type="submit" loading={status === 'loading'} disabled={!input.trim()}>
            <Send className="h-4 w-4" aria-hidden="true" />
            Ask
          </Button>
        </form>
      </Card>

      <div className="mt-4 flex items-start gap-2 text-xs text-slate-500">
        <BookOpen className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <p>Answers come only from documents uploaded to the knowledge base. Upload more PDFs to improve coverage.</p>
      </div>
    </>
  )
}