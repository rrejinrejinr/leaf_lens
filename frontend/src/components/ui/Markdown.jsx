// Minimal Markdown renderer for LLM chat output: bold, italic, and bullet lists.
// No external dependency — Groq's responses only ever use these three.

function renderInline(text, keyPrefix) {
  // Split on **bold** and *italic* while keeping the delimiters, then render each piece.
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g).filter(Boolean)
  return parts.map((part, i) => {
    const key = `${keyPrefix}-${i}`
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={key}>{part.slice(2, -2)}</strong>
    }
    if (part.startsWith('*') && part.endsWith('*')) {
      return <em key={key}>{part.slice(1, -1)}</em>
    }
    return <span key={key}>{part}</span>
  })
}

export default function Markdown({ text }) {
  const lines = text.split('\n')
  const blocks = []
  let currentList = null

  lines.forEach((line, i) => {
    const bulletMatch = line.match(/^[-*]\s+(.*)/)
    if (bulletMatch) {
      if (!currentList) {
        currentList = []
        blocks.push({ type: 'list', items: currentList, key: `list-${i}` })
      }
      currentList.push(bulletMatch[1])
    } else {
      currentList = null
      if (line.trim() === '') {
        blocks.push({ type: 'space', key: `space-${i}` })
      } else {
        blocks.push({ type: 'p', text: line, key: `p-${i}` })
      }
    }
  })

  return (
    <div className="space-y-2">
      {blocks.map((block) => {
        if (block.type === 'space') return null
        if (block.type === 'list') {
          return (
            <ul key={block.key} className="list-disc space-y-1 pl-5">
              {block.items.map((item, i) => (
                <li key={`${block.key}-${i}`}>{renderInline(item, `${block.key}-${i}`)}</li>
              ))}
            </ul>
          )
        }
        return <p key={block.key}>{renderInline(block.text, block.key)}</p>
      })}
    </div>
  )
}
