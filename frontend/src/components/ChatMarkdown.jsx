import { Fragment } from 'react'

function inline(text) {
  const parts = String(text).split(/(\*\*[^*]+\*\*|`[^`]+`)/g)
  return parts.map((part, index) => {
    if (part.startsWith('**') && part.endsWith('**')) return <strong key={index}>{part.slice(2,-2)}</strong>
    if (part.startsWith('`') && part.endsWith('`')) return <code key={index}>{part.slice(1,-1)}</code>
    return <Fragment key={index}>{part}</Fragment>
  })
}

export default function ChatMarkdown({ content }) {
  const lines = String(content || '').split('\n')
  const nodes = []
  let list = []
  let ordered = false

  const flush = () => {
    if (!list.length) return
    const Tag = ordered ? 'ol' : 'ul'
    nodes.push(<Tag key={`list-${nodes.length}`}>{list.map((item,i)=><li key={i}>{inline(item)}</li>)}</Tag>)
    list = []
  }

  lines.forEach((raw, index) => {
    const line = raw.trimEnd()
    if (/^[-*]\s+/.test(line)) {
      if (list.length && ordered) flush()
      ordered = false
      list.push(line.replace(/^[-*]\s+/,''))
      return
    }
    if (/^\d+\.\s+/.test(line)) {
      if (list.length && !ordered) flush()
      ordered = true
      list.push(line.replace(/^\d+\.\s+/,''))
      return
    }
    flush()
    if (!line.trim()) return
    if (line.startsWith('### ')) nodes.push(<h3 key={index}>{inline(line.slice(4))}</h3>)
    else if (line.startsWith('## ')) nodes.push(<h2 key={index}>{inline(line.slice(3))}</h2>)
    else if (line.startsWith('# ')) nodes.push(<h1 key={index}>{inline(line.slice(2))}</h1>)
    else if (line.startsWith('> ')) nodes.push(<p key={index} className="rounded-lg border-l-2 border-amber-400 bg-amber-400/10 px-3 py-2 text-sm text-amber-600 dark:text-amber-200">{inline(line.slice(2))}</p>)
    else nodes.push(<p key={index}>{inline(line)}</p>)
  })
  flush()
  return <div className="prose-chat">{nodes}</div>
}
